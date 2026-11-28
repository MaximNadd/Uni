import pytest

from edge_list_graph import Edge, EdgeListGraph


class TestConstruction:
    def test_empty(self):
        g = EdgeListGraph()
        assert len(g) == 0
        assert g.vertices == set()
        assert g.edges == []
        assert g.directed is False

    def test_directed_flag(self):
        assert EdgeListGraph(directed=True).directed is True


class TestAddEdge:
    def test_adds_endpoints(self):
        g = EdgeListGraph()
        g.add_edge("a", "b")
        assert g.vertices == {"a", "b"}
        assert g.edges == [Edge("a", "b", 1.0)]

    def test_weight(self):
        g = EdgeListGraph()
        g.add_edge("a", "b", weight=2.5)
        assert g.edges[0].weight == 2.5

    def test_duplicate_raises_undirected(self):
        g = EdgeListGraph()
        g.add_edge("a", "b")
        with pytest.raises(ValueError):
            g.add_edge("a", "b")
        with pytest.raises(ValueError):
            g.add_edge("b", "a")

    def test_duplicate_raises_directed(self):
        g = EdgeListGraph(directed=True)
        g.add_edge("a", "b")
        with pytest.raises(ValueError):
            g.add_edge("a", "b")
        g.add_edge("b", "a")  # opposite direction is allowed
        assert len(g) == 2


class TestHasEdge:
    def test_undirected_symmetric(self):
        g = EdgeListGraph()
        g.add_edge(1, 2)
        assert g.has_edge(1, 2)
        assert g.has_edge(2, 1)

    def test_directed_one_way(self):
        g = EdgeListGraph(directed=True)
        g.add_edge(1, 2)
        assert g.has_edge(1, 2)
        assert not g.has_edge(2, 1)


class TestNeighbors:
    def test_undirected(self):
        g = EdgeListGraph()
        g.add_edge(1, 2)
        g.add_edge(1, 3)
        assert sorted(g.neighbors(1)) == [2, 3]
        assert g.neighbors(2) == [1]
        assert g.neighbors(99) == []

    def test_directed(self):
        g = EdgeListGraph(directed=True)
        g.add_edge(1, 2)
        g.add_edge(3, 1)
        assert g.neighbors(1) == [2]
        assert g.neighbors(2) == []


class TestDegree:
    def test_undirected(self):
        g = EdgeListGraph()
        g.add_edge(1, 2)
        g.add_edge(1, 3)
        assert g.degree(1) == 2
        assert g.degree(2) == 1
        assert g.degree(99) == 0

    def test_undirected_self_loop(self):
        g = EdgeListGraph()
        g.add_edge("x", "x")
        assert g.degree("x") == 2

    def test_directed_in_out(self):
        g = EdgeListGraph(directed=True)
        g.add_edge(1, 2)
        g.add_edge(3, 2)
        assert g.in_degree(2) == 2
        assert g.out_degree(2) == 0
        assert g.in_degree(1) == 0
        assert g.out_degree(1) == 1
        assert g.degree(2) == 2  # in + out

    def test_in_out_undirected_raises(self):
        g = EdgeListGraph()
        with pytest.raises(ValueError):
            g.in_degree(1)
        with pytest.raises(ValueError):
            g.out_degree(1)


class TestRemove:
    def test_remove_edge_undirected(self):
        g = EdgeListGraph()
        g.add_edge(1, 2)
        assert g.remove_edge(2, 1) is True
        assert not g.has_edge(1, 2)
        assert g.remove_edge(1, 2) is False

    def test_remove_edge_directed(self):
        g = EdgeListGraph(directed=True)
        g.add_edge(1, 2)
        g.add_edge(2, 1)
        assert g.remove_edge(1, 2) is True
        assert g.has_edge(2, 1)
        assert not g.has_edge(1, 2)

    def test_remove_vertex(self):
        g = EdgeListGraph()
        g.add_edge(1, 2)
        g.add_edge(2, 3)
        g.add_edge(3, 4)
        assert g.remove_vertex(2) is True
        assert 2 not in g.vertices
        assert g.edges == [Edge(3, 4)]
        assert g.remove_vertex(2) is False


class TestMisc:
    def test_iteration(self):
        g = EdgeListGraph()
        g.add_edge(1, 2)
        g.add_edge(2, 3)
        assert [(e.u, e.v) for e in g] == [(1, 2), (2, 3)]

    def test_membership(self):
        g = EdgeListGraph()
        g.add_vertex("iso")
        assert "iso" in g
        assert "nope" not in g

    def test_edges_returns_copy(self):
        g = EdgeListGraph()
        g.add_edge(1, 2)
        snapshot = g.edges
        g.add_edge(2, 3)
        assert len(snapshot) == 1

    def test_repr(self):
        g = EdgeListGraph()
        g.add_edge(1, 2)
        r = repr(g)
        assert "|V|=2" in r and "|E|=1" in r

    def test_edge_tuple_unpack(self):
        e = Edge("a", "b", 3.0)
        u, v = e
        assert (u, v) == ("a", "b")