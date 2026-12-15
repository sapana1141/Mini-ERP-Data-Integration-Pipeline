import importlib
import pkgutil

def load_modules(app):
    import app.modules as modules_pkg

    for _, module_name, _ in pkgutil.iter_modules(modules_pkg.__path__):
        try:
            # Load router dynamically
            router_module = importlib.import_module(f"app.modules.{module_name}.router")

            if hasattr(router_module, "router"):
                app.include_router(router_module.router)
            else:
                print(f" No router found in {module_name}")

            # Load models (VERY IMPORTANT for table creation)
            importlib.import_module(f"app.modules.{module_name}.model")

            print(f" Loaded module: {module_name}")

        except Exception as e:
            print(f" Failed to load module {module_name}: {e}")