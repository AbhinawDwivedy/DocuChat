import pkgutil
import langchain
print(f"Langchain path: {langchain.__path__}")
for loader, module_name, is_pkg in pkgutil.walk_packages(langchain.__path__):
    if "chains" in module_name:
        print(module_name)
