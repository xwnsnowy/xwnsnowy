# Profile maintenance

Run these commands from the repository root with Python 3.10 or newer. There are no third-party packages.

- `python3 tools/art.py` rebuilds all illustrations, including the narrow hero and project covers.
- `python3 -B -m unittest discover -s tools` checks the calendar, streaks, filtering, pagination and SVG output.
- `python3 tools/telemetry.py` refreshes the five public charts. It reads GH_TOKEN from the environment. The scheduled workflow uses GitHub's temporary token and needs no personal token.

The workflow runs at 19:37 UTC, on changes to the telemetry code or workflow on main, and on manual dispatch. It stages the five generated charts and updates only their content hashes in README image URLs so visitors get fresh charts. An API failure leaves the last committed charts in place. A concurrent change to main causes a normal non-fast-forward rejection. Run the workflow again from the latest main in that case.

GitHub's contribution calendar can include anonymous counts if the profile owner enables them. No private names, file contents or contribution details are queried. A rolling 365-day window can differ from the full weeks shown on GitHub. The last calendar day may still be in progress.

The checked-in graphics have a fixed dark background for both GitHub themes. Native text and links inherit GitHub's theme. SVG animations respect reduced motion, and the initial drawing works as a still image. The README uses the default wide cover when a renderer omits picture sources.
