# First Blood

A website for tracking a first house purchase and its mortgage, written in
[Blood](https://github.com/anomalyco/blood).

> **Status:** early. The landing page shows the twelve steps of buying a home in
> England. Nothing is tracked yet.

## Run

```sh
devenv shell -- blood run              # http://127.0.0.1:8080/
PORT=3000 devenv shell -- blood run    # another port
devenv shell -- blood test
```

Run it from the repository root, which holds the `static/` directory. It
listens on localhost only. `PORT` must be 1 to 65535. Ctrl-C or SIGTERM stops
it.

| Route | Answers |
|---|---|
| `GET /` | The landing page |
| `GET /steps.json` | The same steps as JSON |
| `GET /static/...` | Files in `static/` |

Anything else is a 404, or a 405 for the wrong method.

## Planned features

- House shortlist
- Buying checklist with deadlines
- Mortgage amortization and overpayment calculator

## Security

Blood is early pre-alpha, and its cryptography and TLS are unaudited. Run this
site locally or on a private network, and keep real financial data out of the
repository.

## License

[MIT](LICENSE)
