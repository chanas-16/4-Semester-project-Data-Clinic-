class DataClinicError(Exception):
    """Base exception class for DataClinic application errors."""
    pass

class FileLoadError(DataClinicError):
    """Raised when there is an issue loading a CSV, Excel, JSON or code file."""
    pass

class AnalysisError(DataClinicError):
    """Raised when diagnostics or code analysis fail."""
    pass

class HealingError(DataClinicError):
    """Raised when code or dataset healing operations encounter an error."""
    pass
