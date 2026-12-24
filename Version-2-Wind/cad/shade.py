"""Simple shaded pictures from meshes (VTK, off screen)."""
import numpy as np, vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray
def poly(v, f):
    p = vtk.vtkPoints(); p.SetData(numpy_to_vtk(np.asarray(v, float), deep=1)); c = vtk.vtkCellArray(); q = np.c_[np.full(len(f), 3), f].astype(np.int64); c.SetCells(len(f), numpy_to_vtkIdTypeArray(q.ravel(), deep=1)); d = vtk.vtkPolyData(); d.SetPoints(p); d.SetPolys(c); return d
def actors(v, f, color, alpha=1.0, edges=True, matrix=None):
    d = poly(v, f); n = vtk.vtkPolyDataNormals(); n.SetInputData(d); n.SetFeatureAngle(28); n.SplittingOn(); m = vtk.vtkPolyDataMapper(); m.SetInputConnection(n.GetOutputPort()); m.ScalarVisibilityOff(); a = vtk.vtkActor(); a.SetMapper(m); q = a.GetProperty(); q.SetColor(*color); q.SetOpacity(alpha); q.SetAmbient(.25); q.SetDiffuse(.75); q.SetSpecular(.18); q.SetSpecularPower(25); out = [a]
    if edges: e = vtk.vtkFeatureEdges(); e.SetInputData(d); e.SetFeatureAngle(32); e.BoundaryEdgesOn(); e.ManifoldEdgesOff(); e.ColoringOff(); m2 = vtk.vtkPolyDataMapper(); m2.SetInputConnection(e.GetOutputPort()); m2.ScalarVisibilityOff(); b = vtk.vtkActor(); b.SetMapper(m2); b.GetProperty().SetColor(.12, .13, .15); b.GetProperty().SetLineWidth(1.2); b.GetProperty().SetOpacity(min(1, alpha + .2)); out.append(b)
    if matrix is not None:
        M = vtk.vtkMatrix4x4(); [M.SetElement(i, j, float(matrix[i][j])) for i in range(4) for j in range(4)]; [x.SetUserMatrix(M) for x in out]
    return out
def shot(items, path, direction=(1, -1, .7), up=(0, 0, 1), size=(1400, 1000), zoom=1.0, focus=None, scale=None, bg=(1, 1, 1), clip=None):
    """items: list of (vertices, faces, color, alpha, matrix). direction: from the object to the camera. scale: half height of the picture in mm. clip: (point, normal) keeps the side of the normal."""
    R = vtk.vtkRenderer(); R.SetBackground(*bg)
    for v, f, c, al, m in items:
        if clip is not None:
            w = np.asarray(v, float) if m is None else np.asarray(v, float) @ np.asarray(m)[:3, :3].T + np.asarray(m)[:3, 3]
            import manifold3d as mf
            g = mf.Manifold(mf.Mesh(np.asarray(w, np.float32), np.asarray(f, np.uint32))).trim_by_plane(tuple(map(float, clip[1])), float(np.dot(clip[0], clip[1]))); q = g.to_mesh()
            if len(q.tri_verts) == 0: continue
            v, f, m = q.vert_properties[:, :3], q.tri_verts, None
        for a in actors(v, f, c, al, True, m): R.AddActor(a)
    W = vtk.vtkRenderWindow(); W.SetOffScreenRendering(1); W.SetMultiSamples(8); W.SetSize(*size); W.AddRenderer(R); R.SetUseDepthPeeling(1); C = R.GetActiveCamera(); C.ParallelProjectionOn(); b = R.ComputeVisiblePropBounds(); F = focus or [(b[0] + b[1]) / 2, (b[2] + b[3]) / 2, (b[4] + b[5]) / 2]; d = np.array(direction, float); d /= np.linalg.norm(d); C.SetFocalPoint(*F); C.SetPosition(*(np.array(F) + d * 5000)); C.SetViewUp(*up); R.ResetCamera(); C.Zoom(1.25 * zoom)
    if scale: C.SetFocalPoint(*F); C.SetPosition(*(np.array(F) + d * 5000)); C.SetParallelScale(scale)
    R.ResetCameraClippingRange(); L = vtk.vtkLightKit(); L.AddLightsToRenderer(R); W.Render(); g = vtk.vtkWindowToImageFilter(); g.SetInput(W); g.ReadFrontBufferOff(); w = vtk.vtkPNGWriter(); w.SetFileName(path); w.SetInputConnection(g.GetOutputPort()); w.Write()
