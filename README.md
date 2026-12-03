# Lightwell: repairable lighting prototype

A small open-source starting point for a modular holiday string, a wall/accent
light, and one local controller, built around Matter rather than a new protocol.
This first source drop is **a simulator**, not a Matter stack, a controller
app release, a hardware design, a certified device, or a product for sale.

```sh
python3 -m unittest -v
python3 demo.py
```

The simulator applies a scheduled scene to two independent lights, reports a
device that did not respond, and demonstrates that routine control has no
internet dependency. Restart persistence, time zone changes, missed schedules,
commissioning, secure updates, and real devices are not implemented. The
transport interface is the seam for a future real Matter adapter.

## Language: Rust first

Rust is our programming language of choice across all of our products, this one included. New apps, features, tools, services and firmware are written in Rust. Web pages may use HTML, CSS and JavaScript where a browser needs them, with Rust compiled to WebAssembly where it fits. Do not start new work in Swift or any other platform-only language.

Status: Written in Python today. A candidate to port to Rust. Keep the working code running until the port is planned.

## First physical and interoperability milestones

1. Make an unpowered serviceability mock-up. Identify separately replaceable
   light modules, harness, controller, diffuser, mount, and external power unit.
   Record on video whether one failed module can be replaced without a new kit.
2. Have experienced lighting/electrical contributors design the supervised
   low-voltage lab rig and fault tests. No mains wiring, outdoor deployment,
   user-facing hardware, or conformity claims from the mock-up.
3. Pin matching builds of the [Matter SDK](https://github.com/project-chip/connectedhomeip)
   lighting reference and local controller. Verify on/off, dimming and color on
   one lab light, add the second light, and repeat on a LAN without the internet.
   Use development credentials only; never ship test attestation or setup secrets.
4. Publish measured test results, editable CAD, board and firmware sources, a
   versioned parts list, connector and compatibility documentation, and repair
   instructions. Matter handles communication, not physical interchangeability.
5. Treat electrical/regulatory compliance and
   [Matter certification](https://csa-iot.org/certification/why-certify/)
   as separate launch gates. This code does not confer either.

[Project page](https://hellolightwell.com/) · [Contributor work](https://jobley.ai/volunteer/#lightwell-open-lighting)
