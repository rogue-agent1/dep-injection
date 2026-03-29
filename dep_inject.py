#!/usr/bin/env python3
"""dep_inject - IoC container with constructor injection."""
import argparse, inspect

class Container:
    def __init__(self):
        self._singletons = {}; self._factories = {}; self._instances = {}
    def register(self, interface, impl, singleton=False):
        self._factories[interface] = (impl, singleton)
    def instance(self, interface, obj):
        self._instances[interface] = obj
    def resolve(self, interface):
        if interface in self._instances: return self._instances[interface]
        if interface in self._singletons: return self._singletons[interface]
        if interface not in self._factories:
            raise KeyError(f"No registration for {interface}")
        impl, singleton = self._factories[interface]
        if callable(impl) and not isinstance(impl, type):
            obj = impl(self)
        else:
            sig = inspect.signature(impl.__init__)
            params = {}
            for name, param in sig.parameters.items():
                if name == "self": continue
                if param.annotation != inspect.Parameter.empty:
                    params[name] = self.resolve(param.annotation)
            obj = impl(**params)
        if singleton: self._singletons[interface] = obj
        return obj

class Logger:
    def log(self, msg): return f"LOG: {msg}"

class Database:
    def __init__(self, logger: "Logger" = None):
        self.logger = logger
    def query(self, sql):
        if self.logger: self.logger.log(f"Query: {sql}")
        return f"Result of {sql}"

class UserService:
    def __init__(self, db: "Database" = None, logger: "Logger" = None):
        self.db = db; self.logger = logger
    def get_user(self, id):
        return self.db.query(f"SELECT * FROM users WHERE id={id}") if self.db else None

def main():
    p = argparse.ArgumentParser(description="Dependency injection"); args = p.parse_args()
    c = Container()
    c.register("Logger", Logger, singleton=True)
    c.register("Database", lambda cont: Database(cont.resolve("Logger")), singleton=True)
    c.register("UserService", lambda cont: UserService(cont.resolve("Database"), cont.resolve("Logger")))

    svc = c.resolve("UserService")
    print("Dependency Injection Container\n")
    print(f"  Logger singleton: {c.resolve('Logger') is c.resolve('Logger')}")
    print(f"  DB singleton: {c.resolve('Database') is c.resolve('Database')}")
    print(f"  UserService: {svc.get_user(42)}")
    print(f"  Logger.log: {svc.logger.log('Hello DI')}")

if __name__ == "__main__":
    main()
