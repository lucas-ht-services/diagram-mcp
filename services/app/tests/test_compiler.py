from app.core.diagram.compiler import compile_spec
from app.core.diagram.models import DiagramSpec


ICON_PATHS: dict[str, str] = {
    "aws/ec2": "/icons/aws/ec2.svg",
    "aws/rds": "/icons/aws/rds.svg",
    "aws/s3": "/icons/aws/s3.svg",
    "k8s/pod": "/icons/k8s/pod.svg",
}


def _no_icon(_icon_id: str) -> None:
    return None


def _fake_icon(icon_id: str) -> str | None:
    return ICON_PATHS.get(icon_id)


def test_minimal_node() -> None:
    spec = DiagramSpec(nodes=[{"id": "a", "label": "Hello"}])
    assert compile_spec(spec, _no_icon) == "a: Hello\n"


def test_node_with_shape() -> None:
    spec = DiagramSpec(nodes=[{"id": "db", "label": "Database", "shape": "cylinder"}])
    expected = "db: Database {\n  shape: cylinder\n}\n"
    assert compile_spec(spec, _no_icon) == expected


def test_node_with_icon_resolved() -> None:
    spec = DiagramSpec(nodes=[{"id": "srv", "label": "Server", "icon": "aws/ec2"}])
    expected = "srv: Server {\n  icon: /icons/aws/ec2.svg\n}\n"
    assert compile_spec(spec, _fake_icon) == expected


def test_node_with_icon_not_found() -> None:
    spec = DiagramSpec(nodes=[{"id": "x", "label": "Unknown", "icon": "missing/icon"}])
    assert compile_spec(spec, _fake_icon) == "x: Unknown\n"


def test_node_with_style() -> None:
    spec = DiagramSpec(
        nodes=[
            {
                "id": "web",
                "label": "Web",
                "style": {"fill": "#e3f2fd", "stroke": "#1565c0", "border_radius": 8},
            }
        ],
    )
    expected = (
        "web: Web {\n"
        '  style.fill: "#e3f2fd"\n'
        '  style.stroke: "#1565c0"\n'
        "  style.border-radius: 8\n"
        "}\n"
    )
    assert compile_spec(spec, _no_icon) == expected


def test_simple_edge() -> None:
    spec = DiagramSpec(
        nodes=[{"id": "a", "label": "A"}, {"id": "b", "label": "B"}],
        edges=[{"from_id": "a", "to_id": "b", "label": "connects"}],
    )
    expected = "a: A\nb: B\n\na -> b: connects\n"
    assert compile_spec(spec, _no_icon) == expected


def test_edge_styles() -> None:
    spec = DiagramSpec(
        nodes=[
            {"id": "a", "label": "A"},
            {"id": "b", "label": "B"},
            {"id": "c", "label": "C"},
            {"id": "d", "label": "D"},
        ],
        edges=[
            {"from_id": "a", "to_id": "b", "style": "dashed"},
            {"from_id": "b", "to_id": "c", "style": "dotted"},
            {"from_id": "c", "to_id": "d", "style": "animated"},
        ],
    )
    result = compile_spec(spec, _no_icon)
    assert "style.stroke-dash: 5" in result
    assert "style.stroke-dash: 2" in result
    assert "style.animated: true" in result


def test_edge_directions() -> None:
    spec = DiagramSpec(
        nodes=[{"id": "a", "label": "A"}, {"id": "b", "label": "B"}],
        edges=[
            {"from_id": "a", "to_id": "b", "direction": "<->", "label": "sync"},
            {"from_id": "b", "to_id": "a", "direction": "<-", "label": "back"},
        ],
    )
    result = compile_spec(spec, _no_icon)
    assert "a <-> b: sync" in result
    assert "b <- a: back" in result


def test_direction_and_title() -> None:
    spec = DiagramSpec(
        title="My Diagram",
        direction="right",
        nodes=[{"id": "a", "label": "A"}],
    )
    result = compile_spec(spec, _no_icon)
    assert result.startswith("title: |md My Diagram |\ndirection: right\n")
    assert "a: A" in result


def test_group_with_children() -> None:
    spec = DiagramSpec(
        nodes=[
            {"id": "svc1", "label": "Service A"},
            {"id": "svc2", "label": "Service B"},
        ],
        groups=[{"id": "vpc", "label": "VPC", "children": ["svc1", "svc2"]}],
    )
    expected = "vpc: VPC {\n  svc1: Service A\n  svc2: Service B\n}\n"
    assert compile_spec(spec, _no_icon) == expected


def test_group_with_icon_and_styled_children() -> None:
    spec = DiagramSpec(
        nodes=[
            {"id": "pod1", "label": "Pod 1", "shape": "hexagon", "icon": "k8s/pod"},
            {"id": "pod2", "label": "Pod 2", "shape": "hexagon"},
        ],
        groups=[
            {
                "id": "cluster",
                "label": "K8s Cluster",
                "icon": "aws/ec2",
                "style": {"fill": "#f5f5f5"},
                "children": ["pod1", "pod2"],
            }
        ],
    )
    result = compile_spec(spec, _fake_icon)
    assert "cluster: K8s Cluster {" in result
    assert "  icon: /icons/aws/ec2.svg" in result
    assert '  style.fill: "#f5f5f5"' in result
    assert "  pod1: Pod 1 {" in result
    assert "    shape: hexagon" in result
    assert "    icon: /icons/k8s/pod.svg" in result
    assert "  pod2: Pod 2 {" in result


def test_full_diagram() -> None:
    spec = DiagramSpec(
        title="AWS Architecture",
        direction="right",
        nodes=[
            {"id": "client", "label": "Client", "shape": "person"},
            {
                "id": "lb",
                "label": "Load Balancer",
                "shape": "hexagon",
                "icon": "aws/ec2",
                "style": {"fill": "#e3f2fd", "shadow": True},
            },
            {"id": "api", "label": "API", "shape": "rectangle"},
            {"id": "db", "label": "RDS", "shape": "cylinder", "icon": "aws/rds"},
            {"id": "store", "label": "S3", "shape": "cloud", "icon": "aws/s3"},
        ],
        edges=[
            {"from_id": "client", "to_id": "lb", "label": "HTTPS"},
            {"from_id": "lb", "to_id": "backend.api"},
            {"from_id": "backend.api", "to_id": "db", "label": "SQL", "style": "dashed"},
            {"from_id": "backend.api", "to_id": "store", "style": "animated"},
            {
                "from_id": "db",
                "to_id": "store",
                "direction": "<->",
                "label": "backup",
                "style": "dotted",
            },
        ],
        groups=[
            {
                "id": "backend",
                "label": "Backend",
                "style": {"fill": "#f0f4c3"},
                "children": ["api"],
            }
        ],
    )
    result = compile_spec(spec, _fake_icon)

    assert "title: |md AWS Architecture |" in result
    assert "direction: right" in result

    assert "client: Client {\n  shape: person\n}" in result
    assert "icon: /icons/aws/ec2.svg" in result
    assert "style.shadow: true" in result
    assert "icon: /icons/aws/rds.svg" in result
    assert "icon: /icons/aws/s3.svg" in result

    assert "backend: Backend {" in result
    assert '  style.fill: "#f0f4c3"' in result
    assert "  api: API {" in result

    assert "client -> lb: HTTPS" in result
    assert "lb -> backend.api" in result
    assert "style.stroke-dash: 5" in result  # dashed
    assert "style.animated: true" in result  # animated
    assert "db <-> store: backup" in result  # bidirectional
    assert "style.stroke-dash: 2" in result  # dotted
