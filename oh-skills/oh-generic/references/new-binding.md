# New Binding

<!-- KEYWORDS: new binding, create_openhab_binding_skeleton.sh, skeleton, discovery mechanism decision, thing model, representation property -->

## Creating a New Binding

1. Run `bundles/create_openhab_binding_skeleton.sh` from the `openhab-addons` repo root (or the
   `.cmd` variant on Windows) to scaffold the Maven module, package layout, and boilerplate
   (`XSenseHandlerFactory`-style factory, `addon.xml`, `feature.xml`, `pom.xml`).
2. **Before writing handlers, research and decide the discovery mechanism** — don't default to
   "no discovery" or copy whatever the last binding did. Check: does the vendor have mDNS/UPnP/
   Bonjour advertisement? A cloud account API that enumerates devices? A local scan protocol? This
   decision shapes the thing model (is there an account/bridge level at all?) and should be made
   once, deliberately, before the handler skeleton is filled in.
3. Design the thing model (bridge hierarchy, representation properties, config classes) before the
   first channel — retrofitting a bridge level later is a breaking change for existing users.
4. Support **both** dynamic discovery and manual `.things` file configuration from day one: handlers
   must work from `getConfigAs()` alone, with discovery as an optional convenience layer on top,
   never a hard dependency.
