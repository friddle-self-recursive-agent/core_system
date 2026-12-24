# Workflow

A Workflow defines the transitions of a Run. Each edge maps a phase and a decision to a target. An unmatched decision leaves the phase unchanged. Bind maps a destination input to an output from the current dispatch. The six units are gate, connectops, nodeExecute, agent, service and workflow. The typed adapter registry checks offline contracts. Production uses inline nodes. See [phase tables](https://github.com/friddle-self-recursive-agent/core_system_instance/blob/main/runtime/workflow.md).

[Chinese source](../../../concepts/workflow.md)
