// npm run seed: reset the database to the sample data, after asking.

import { runOrExit, setup } from "./lib.mjs";

setup();
runOrExit("uv", ["run", "--no-sync", "python", "-m", "status.cli", "seed"]);
