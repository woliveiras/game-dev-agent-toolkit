# Reproduce a player-reported loss of state

Start with the inputs and scene used by the player. Observe a successful interaction before the reported interruption, then repeat the interaction from a valid position. Check both the visible result and the number of times the game awards it. Exercise the intentional restart separately.

Put the smallest reproducer into the project's integration suite. Run it on the faulty behavior and the repair. Keep layout changes and explicit gameplay resets independently testable.
