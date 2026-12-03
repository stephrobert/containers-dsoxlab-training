# Which component is saturated?

A quote API is made of two supplied components: a gateway and a worker, which
uses CPU. Today, its traces cannot follow a request from one component to the
other, and its logs expose sensitive headers. Configure the stack in
`/opt/dsoxlab-compose-correlation-et-saturation`, without rewriting either
application.

## The supplied settings

Each component reads three environment variables:

- `ROLE` is `gateway` or `worker`;
- `CORRELATE` is `"1"` to keep the received `X-Request-ID` header, `"0"`
  otherwise;
- `SAFE_LOGS` is `"1"` to log only safe fields, `"0"` to also log every
  received header.

`/quote?quantity=N` returns a quote. The worker uses 0.12 seconds of CPU per
quote.

## What you must do

1. Configure the supplied stack, project
   `dsoxlab-compose-correlation-et-saturation-stack`, in
   `/opt/dsoxlab-compose-correlation-et-saturation`. No code to write.
2. Each request carries an `X-Request-ID` header. The same value must appear in
   the gateway's JSON trace, in the worker's, and in the response. A quantity
   from 1 to 20 returns `quantity` and `total_cents`, at 125 cents per item. An
   invalid quantity returns HTTP 400.
3. Set hard CPU quotas: one CPU for the gateway, a quarter CPU for the worker.
4. With these settings, the saturation must show on the worker. The check sends
   16 requests itself, four at a time, and reads `cpu.stat` in each container's
   cgroup. The worker must have been actually throttled, must have used at least
   100,000 microseconds of CPU per request, and more than twice the gateway.
   You have nothing to measure or hand in: your quotas produce this result.
5. No log contains the `Authorization` header. The check also puts a secret
   value made up for the occasion in its requests: it must not appear in any
   log. Logs keep only the component, the event, the `request_id`, the quantity
   and the total.
6. Keep the supplied image, the labels and private cgroup namespaces, with no
   added capability and no privileged container. Recreate the stack from your
   Compose declaration: a setting made by hand does not survive recreation.

## How it is checked

The checks read the state of the stack and run the load themselves.

The log check also makes sure it can refuse. It starts a separate copy of your
stack, with your quotas and your correlation, but with `SAFE_LOGS: "0"` on the
worker. That copy must be refused. The check then removes it, without printing
raw logs or secrets.
