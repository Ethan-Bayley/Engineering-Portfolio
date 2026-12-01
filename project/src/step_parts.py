"""Read a STEP assembly into named, placed, meshed parts (OpenCASCADE through OCP; pip install cadquery-ocp).

    python project/src/step_parts.py <file.step>            # list every part: name, triangles, bounding box (mm)

Used by step_render.py. Each leaf of the assembly tree becomes a Part with the full path of names, so a part can be
picked by name ("Outside Gear") or by any assembly above it.
"""
import sys
from dataclasses import dataclass

import numpy as np
from OCP.BRep import BRep_Tool
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_ChildIterator, TDF_Label
from OCP.TDocStd import TDocStd_Document
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.XCAFDoc import XCAFDoc_DocumentTool


@dataclass
class Part:
    path: tuple          # names from the top assembly down to this part
    tris: np.ndarray     # (n, 3, 3) triangle corners, mm, assembly frame

    @property
    def name(self):
        return self.path[-1]


def _name(label):
    attr = TDataStd_Name()
    if label.FindAttribute(TDataStd_Name.GetID_s(), attr):
        return attr.Get().ToExtString()
    return "?"


def _mesh(shape, deflection):
    BRepMesh_IncrementalMesh(shape, deflection, False, 0.5, True)
    out = []
    exp = TopExp_Explorer(shape, TopAbs_FACE)
    while exp.More():
        face = TopoDS.Face(exp.Current())
        loc = TopLoc_Location()
        tri = BRep_Tool.Triangulation_s(face, loc)
        if tri is not None:
            trsf = loc.Transformation()
            pts = np.array([[p.X(), p.Y(), p.Z()] for p in
                            (tri.Node(i).Transformed(trsf) for i in range(1, tri.NbNodes() + 1))])
            idx = np.array([tri.Triangle(i).Get() for i in range(1, tri.NbTriangles() + 1)]) - 1
            if face.Orientation() == TopAbs_REVERSED:
                idx = idx[:, ::-1]
            out.append(pts[idx])
        exp.Next()
    return np.concatenate(out) if out else np.zeros((0, 3, 3))


def load(path, deflection=0.15):
    doc = TDocStd_Document(TCollection_ExtendedString("doc"))
    reader = STEPCAFControl_Reader()
    reader.SetNameMode(True)
    if reader.ReadFile(str(path)) != IFSelect_RetDone:
        sys.exit(f"cannot read {path}")
    reader.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
    parts = []

    def walk(label, names, loc):
        ref = TDF_Label()
        if st.IsReference_s(label):
            st.GetReferredShape_s(label, ref)
            loc = loc.Multiplied(st.GetLocation_s(label))
            names = names + (_name(ref) if _name(label) in ("?", "") else _name(label),)
            label = ref
        else:
            names = names + (_name(label),)
        if st.IsAssembly_s(label):
            it = TDF_ChildIterator(label, False)       # an assembly's components are its child labels
            while it.More():
                if st.IsReference_s(it.Value()):
                    walk(it.Value(), names, loc)
                it.Next()
        else:
            shape = st.GetShape_s(label).Moved(loc)
            tris = _mesh(shape, deflection)
            if len(tris):
                parts.append(Part(names, tris))

    # top-level shapes are children of the shape tool's base label; walk the ones nothing else uses
    it = TDF_ChildIterator(st.BaseLabel(), False)
    while it.More():
        if st.IsFree_s(it.Value()) and st.IsShape_s(it.Value()):
            walk(it.Value(), (), TopLoc_Location())
        it.Next()
    return parts


if __name__ == "__main__":
    for p in load(sys.argv[1]):
        lo, hi = p.tris.reshape(-1, 3).min(0), p.tris.reshape(-1, 3).max(0)
        print(f"{len(p.tris):7d}  {' / '.join(p.path[1:])}  [{lo.round(0)} .. {hi.round(0)}]")
