# Architecture

The engine is intentionally portable Python with no provider-specific API
dependency. Models capture projects, assets, and evidence; asset inspection
records SHA-256 and actual image dimensions; PDF assembly uses ReportLab;
validation uses PyMuPDF. Image generation is an explicit provider interface and
raises a clear unavailable error until a supported provider is selected.

Protocol-dependent modules remain blocked until the original ABC Protocol PDF
is supplied. Manual image imports can be recorded without external services.
