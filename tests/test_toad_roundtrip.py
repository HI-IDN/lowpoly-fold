"""Faults that made the traced toad template (lowpoly-trace bench/toad) fold back deformed."""

import unittest

import numpy as np

from lowpoly_fold.fold3d import Assembly, FlatPiece, Label, _apply_traced_edges, fold_kinds_read

# A cone slit as the toad's hat pieces have it (piece-02-01, number 121), relative to the slit
# tip T, svg y down. The slit opens to the right between the plain edge T->P and a triangular
# tab whose fold runs T->F. The trace put the tab's tip T' 0.9 mm beside T, so the tab's cut
# T'->G crosses its fold about 10 mm out and split the fold into a 10 mm and a 71 mm piece.
T, P, T_OFF, G, F = (0.0, 0.0), (80.0, 16.0), (0.2, -0.9), (76.0, -0.2), (81.5, -6.5)
SLIT = [P, T, T_OFF, G, F, (80.0, -60.0), (-40.0, -60.0), (-40.0, 60.0), (80.0, 60.0)]


def slit_piece(outline=SLIT) -> FlatPiece:
    piece = FlatPiece("piece-01-01", "hat_white", list(outline), [(T, F, "valley")])
    piece.split_faces()
    return piece


def strip(kinds: list[str], tab_kind: str | None = None, pid: str = "piece-01-01") -> FlatPiece:
    """A 10 mm strip with a fold every 10 mm, of the given kinds; with tab_kind, one more fold
    of that kind and a tab beyond it."""
    folds = kinds + ([tab_kind] if tab_kind else [])
    width = 10.0 * (len(folds) + 1)
    piece = FlatPiece(pid, "card", [(0, 0), (width, 0), (width, 10), (0, 10)],
                      [((10.0 * (i + 1), 0.0), (10.0 * (i + 1), 10.0), k) for i, k in enumerate(folds)])
    piece.split_faces()
    if tab_kind:
        max(piece.faces, key=lambda f: max(piece.points[v][0] for v in f.vertices)).tab = True
    return piece


class SlitTipTests(unittest.TestCase):
    def test_tab_tip_beside_the_slit_tip_does_not_split_the_tab_fold(self):
        piece = slit_piece()
        t, f = piece.vertex(T), piece.vertex(F)
        edges = {frozenset(e) for face in piece.faces for e in piece.face_edges(face)}
        self.assertIn(frozenset((t, f)), edges, "the tab fold is one edge, T to F")
        self.assertEqual(len(piece.faces), 2)
        self.assertNotIn(T_OFF, [tuple(np.round(p, 3)) for p in piece.outline])
        tab = [face for face in piece.faces if len(face.vertices) == 3]
        self.assertEqual(len(tab), 1)
        self.assertEqual(set(tab[0].vertices), {t, piece.vertex(G), f})

    def test_a_corner_that_does_not_cross_the_fold_stays(self):
        outline = list(SLIT)
        outline[2] = (0.2, 0.9)         # beside the tip, but on the slit side: nothing crosses
        piece = slit_piece(outline)
        self.assertIn((0.2, 0.9), [tuple(np.round(p, 3)) for p in piece.outline])


class TracedEdgeTests(unittest.TestCase):
    def test_the_trace_table_ties_a_number_to_its_line_across_a_narrow_slit(self):
        piece = slit_piece()
        # Read along the slit right at its tip, nearer the plain edge than the tab fold.
        label = Label("121", np.array([5.0, 0.4]), 11.3, True)
        piece.labels.append(label)
        piece.mark_labels()
        row = {"number": "121", "side": "tab", "x_mm": "5.0", "y_mm": "0.4",
               "line_mm": f"{T[0]} {T[1]} {F[0]} {F[1]}"}
        _apply_traced_edges(piece, [row])
        self.assertEqual(frozenset(label.edge), frozenset((piece.vertex(T), piece.vertex(F))))
        self.assertTrue(label.tab)

    def test_a_row_without_a_line_leaves_the_guess(self):
        piece = slit_piece()
        label = Label("34", np.array([40.0, 8.5]), 11.3, True)
        piece.labels.append(label)
        piece.mark_labels()
        guess = label.edge
        _apply_traced_edges(piece, [{"number": "34", "side": "none", "x_mm": "40", "y_mm": "8.5", "line_mm": ""}])
        self.assertEqual(label.edge, guess)


class FoldKindTests(unittest.TestCase):
    def test_pepakura_kinds_are_believed(self):
        pieces = [strip(["mountain", "valley"] * 6, "valley", f"piece-01-{i:02d}") for i in range(1, 3)]
        pieces += [strip(["valley"] * 6, "mountain", f"piece-02-{i:02d}") for i in range(1, 3)]
        self.assertEqual(fold_kinds_read(pieces), (True, True))

    def test_every_fold_one_kind_is_a_misread(self):
        # the traced toad: 317 folds, every one read as mountain
        pieces = [strip(["mountain"] * 6, "mountain", f"piece-01-{i:02d}") for i in range(1, 5)]
        self.assertEqual(fold_kinds_read(pieces), (False, False))
        asm = Assembly(pieces)
        self.assertTrue(all(row[6] == 0 for row in asm.folds()), "the solver does not force them")
        self.assertTrue(all(row[6] == -1 for row in asm.read_folds()), "they still say where to start")

    def test_tabs_drawn_alike_do_not_give_seam_directions(self):
        # bench/objtemplate.py: inner folds both kinds, every tab a valley
        pieces = [strip(["mountain", "valley"], "valley", f"piece-01-{i:02d}") for i in range(1, 21)]
        self.assertEqual(fold_kinds_read(pieces), (True, False))
        self.assertTrue(all(row[6] != 0 for row in Assembly(pieces).folds()), "inner folds still pull")

    def test_a_small_model_of_one_kind_is_believed(self):
        self.assertEqual(fold_kinds_read([strip(["valley"] * 3, "valley")]), (True, True))


if __name__ == "__main__":
    unittest.main()
