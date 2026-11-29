# Allsafe Ops
Read IMPLEMENTATION_STATUS.md and docs/SECURITY.md before provider changes. Run `python -m unittest discover -s tests -v` for regression tests. Set ALLSAFE_OPS_LIVE_DOCKER=1 to include disposable Docker tests. Keep private handler data outside static assets. Never attach to an existing user VM. Changes to scenario handlers require source review and a real guest test. Use synthetic records only. Keep the optional notification service external.

## Documentation style

Apply Rule 3. Use human-friendly ASD-STE100 Simplified Technical English in documentation and project replies. Keep exact technical terms, product names, and domain jargon. Use everyday words and active voice around technical terms. Put one idea in each sentence. Aim for 20 words or fewer per sentence. Use the same term for the same concept. Avoid idioms, metaphors, and filler. Start with the main response. Skip the restatement and closing summary unless the reader asks for one.
