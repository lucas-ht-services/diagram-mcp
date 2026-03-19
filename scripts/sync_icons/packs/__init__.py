from .aws import AwsPackProcessor
from .azure import AzurePackProcessor
from .base import PackProcessor
from .cncf import CncfPackProcessor
from .gcp import GcpPackProcessor
from .k8s import K8sPackProcessor
from .lucide import LucidePackProcessor
from .simple_icons import SimpleIconsPackProcessor


ALL_PROCESSORS: dict[str, type[PackProcessor]] = {
    "aws": AwsPackProcessor,
    "azure": AzurePackProcessor,
    "gcp": GcpPackProcessor,
    "simple_icons": SimpleIconsPackProcessor,
    "cncf": CncfPackProcessor,
    "k8s": K8sPackProcessor,
    "lucide": LucidePackProcessor,
}

__all__ = ["ALL_PROCESSORS"]
