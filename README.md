# Media handoff decision for Conductor OSS

Use this decision step between [Giky API](https://gikyapi.com/) media generation and asset delivery. Give it the `status` from an existing task and your own Boolean `manualApproval` policy. The workflow returns a route for downstream handling without generating media, fetching assets, or changing the existing task.

The sample uses Conductor's built-in `JSON_JQ_TRANSFORM` task. Start a local Conductor OSS instance and register the definition with `conductor workflow create workflow.json`. Then start `giky_media_handoff_decision` with the two input parameters using the Conductor CLI or API. See [register and run a JSON workflow](https://docs.conductor-oss.org/quickstart/first-workflow.html).

For example, `{"status":"succeeded","manualApproval":true}` returns `{"decision":{"route":"human_approval"}}`. A completed job without a manual review requirement returns `handoff`. A provider `needs_review` state returns `investigate_provider_status`, a failed job returns `investigate_failed_task`, and an in-progress job returns `wait_for_next_status`. Missing or unrecognized input returns `invalid_input`.

The decision itself requires no credentials. Reading the status of your real media task uses your own credentials and the [Giky API developer documentation](https://gikyapi.com/docs/). Extract only `status` before passing the two inputs. Conductor may persist workflow inputs. Avoid supplying credentials, raw task responses, or asset URLs. The route is a signal for your own review or delivery system. This sample performs no delivery and makes no calls to the hosted API.
