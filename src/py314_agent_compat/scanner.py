import ast
import os
from pathlib import Path
from packaging.requirements import Requirement

# Known Python 3.14 breaking changes / C-API deprecations / agent framework gotchas
KNOWN_ISSUES = {
    "greenlet": {
        "max_safe": "3.1.1",
        "reason": "C-API stack layout changes in Python 3.14 break greenlet context switching used by async agent loops."
    },
    "pydantic": {
        "max_safe": "2.10.0",
        "reason": "Internal schema building uses deprecated frame inspection APIs modified in 3.14."
    },
    "uvloop": {
        "max_safe": "0.21.0",
        "reason": "Event loop struct changes in 3.14 require updated event loop bindings."
    }
}

DEPRECATED_AST_PATTERNS = {
    "ast.Str": "Direct use of ast.Str is removed in 3.14; use ast.Constant.",
    "ast.NameConstant": "ast.NameConstant is removed in 3.14; use ast.Constant.",
}

class CompatibilityScanner:
    def __init__(self, project_path: str):
        self.project_path = Path(project_path)
        self.issues = []

    def scan(self) -> dict:
        req_issues = self._scan_requirements()
        code_issues = self._scan_source_code()
        return {
            "project": str(self.project_path),
            "dependency_issues": req_issues,
            "code_issues": code_issues,
            "status": "FAIL" if (req_issues or code_issues) else "PASS"
        }

    def _scan_requirements(self) -> list:
        issues = []
        req_files = list(self.project_path.glob("requirements*.txt")) + list(self.project_path.glob("pyproject.toml"))
        
        for rf in req_files:
            if rf.name.endswith(".txt"):
                content = rf.read_text(encoding="utf-8")
                for line in content.splitlines():
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    try:
                        req = Requirement(line)
                        name = req.name.lower()
                        if name in KNOWN_ISSUES:
                            issues.append({
                                "file": str(rf.relative_to(self.project_path)),
                                "package": name,
                                "specifier": str(req.specifier),
                                "warning": KNOWN_ISSUES[name]["reason"],
                                "recommended_fix": f"Upgrade {name} to >={KNOWN_ISSUES[name]['max_safe']}"
                            })
                    except Exception:
                        pass
        return issues

    def _scan_source_code(self) -> list:
        issues = []
        py_files = list(self.project_path.glob("**/*.py"))
        
        for pf in py_files:
            try:
                tree = ast.parse(pf.read_text(encoding="utf-8"))
                for node in ast.walk(tree):
                    node_type = type(node).__name__
                    if node_type in ["Str", "NameConstant"]:
                        issues.append({
                            "file": str(pf.relative_to(self.project_path)),
                            "line": getattr(node, "lineno", 0),
                            "construct": node_type,
                            "warning": DEPRECATED_AST_PATTERNS.get(f"ast.{node_type}", "Deprecated AST construct.")
                        })
            except SyntaxError as e:
                issues.append({
                    "file": str(pf.relative_to(self.project_path)),
                    "line": e.lineno,
                    "construct": "SyntaxError",
                    "warning": f"Possible Python 3.14 syntax incompatibility: {e.msg}"
                })
        return issues
