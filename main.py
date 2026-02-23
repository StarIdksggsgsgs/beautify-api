from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import subprocess
import tempfile

try:
    import luaparser
except ImportError:
    luaparser = None

app = FastAPI(title="Beautify API", version="1.0")

class BeautifyRequest(BaseModel):
    language: str
    code: str

@app.post("/api/v1/beautify")
async def beautify(request: BeautifyRequest):
    lang = request.language.lower()
    code = request.code

    if lang == "python":
        return {"beautified": beautify_python(code)}
    elif lang in ["lua", "luau"]:
        if not luaparser:
            raise HTTPException(status_code=500, detail="Lua parser not installed")
        return {"beautified": beautify_lua(code)}
    else:
        raise HTTPException(status_code=400, detail="Unsupported language")

def beautify_python(code: str) -> str:
    """Beautify Python code using black"""
    try:
        import black
        return black.format_str(code, mode=black.FileMode())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def beautify_lua(code: str) -> str:
    """Basic Lua beautifier using luaparser"""
    from luaparser import ast
    from luaparser.utils import visitors

    try:
        tree = ast.parse(code)
        formatted_lines = []

        class LuaPrettyPrinter(visitors.Visitor):
            indent = 0
            def generic_visit(self, node):
                line = getattr(node, 'lineno', None)
                if line:
                    formatted_lines.append('    ' * self.indent + getattr(node, 'name', str(node)))
                return super().generic_visit(node)

        LuaPrettyPrinter().visit(tree)
        return "\n".join(formatted_lines)
    except Exception as e:
        return code  # fallback to raw code
