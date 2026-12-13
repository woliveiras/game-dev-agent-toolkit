# Durable progress

Start from an existing failing save or ask what loss on quit is acceptable. Work on synthetic copies in a disposable directory. Keep personal profiles out of logs. Leave transient pause flags in memory unless exact resume requires them.

1. Choose the smallest unit. Independent victory markers can preserve later wins on replay. Keep settings, profile and run separate. For exact resume include pending actions, timers, world changes, random state and receipt IDs. A starting seed alone replays the beginning.
2. Identify the irreversible action. Persist the outcome and unique grant receipt together before exposing success. Reject stale generations. Serialize writers. If publication fails, retain prior state. If acknowledgment fails after publication, reread and reconcile by ID before retrying.
3. Validate version, types, ranges and references before applying anything. Migrate one version at a time into a fresh object. Preserve zero. Block automatic writes for unknown newer formats. Keep originals and offer explicit recovery when no valid copy survives.
4. Stage, close, read back and validate before promotion. Scan valid generations if a hint is stale. Protect the previous good copy. Verify backend guarantees on the target device.
5. Interrupt both sides of publication. Inject a corrupt file, stale writer, duplicate reward and failed promotion. Reload twice in fresh processes. Compare the next action with continuous play and check that original bytes survive. Record the recovery path and limits.
