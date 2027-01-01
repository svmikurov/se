# Dependency Injection

## Components

- Containers from the `dependency-injector` library with declared dependencies.
- Dependency factories for the `fastapi` framework, designed for injection via `Depends()`.

Configure the `fastapi` dependencies so that they depend on `dependency-injector`
only within the scope of this package.