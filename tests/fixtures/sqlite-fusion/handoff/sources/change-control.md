# Revision 2 Change-Control Bulletin

Fictional project source: release engineering bulletin CC-14; approved for Revision 2 live imports. It supplements the Import Handoff Contract and is part of Revision 2 immediately. It has no effect on Revision 1 or the preview lane.

For a non-error outcome in Revision 2's live lane, the caller must state the review hold flag. If it is true, use `cedar-31` instead of the normal live destination, whether the operation succeeded or a row was ignored. If it is false, use the contract's normal live destination. If the flag is missing, do not guess a destination. Errors retain the contract's error destination, even if lane or hold information is absent.
