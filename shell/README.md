# Agent sandboxing

Experiments with running AI coding agents inside isolated, controlled
execution environments.

## NVIDIA OpenShell

`openshell/` contains experiments with NVIDIA OpenShell: a policy-governed
runtime that can restrict an agent's filesystem, process, network, and provider
access. Topics may include sandbox images, reusable templates, OpenCode
configuration, Git hooks, and provider credentials.

## Docker agent sandboxes

`docker/` is for Docker's own agent-sandboxing capabilities and workflows.
This is separate from using Docker as an OpenShell compute runtime or building
an OCI image for an OpenShell sandbox. Those OpenShell-specific uses belong in
`openshell/`, not here.

Both approaches are explored as learning exercises. Examples may be incomplete
or contain errors and should be reviewed before use in sensitive or production
environments.
