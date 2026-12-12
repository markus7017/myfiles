import sys
p=sys.argv[1]+'/bundles/org.openhab.binding.shelly/src/main/java/org/openhab/binding/shelly/internal/handler/ShellyBaseHandler.java'
s=open(p).read()
a='''    @Override
    protected void updateStatus(ThingStatus status, @Nullable String description) {
        if (shouldUpdateStatus()) {
            super.updateStatus(status, description);
        }
    }

    @Override
    protected void updateStatus(ThingStatusDetail statusDetail, @Nullable String description) {
        if (shouldUpdateStatus()) {
            super.updateStatus(statusDetail, description);
        }
    }'''
b='''    protected void updateStatus(ThingStatus status, @Nullable String description) {
        if (shouldUpdateStatus()) {
            super.updateStatus(status, ThingStatusDetail.NONE, description);
        }
    }

    protected void updateStatus(ThingStatusDetail statusDetail, @Nullable String description) {
        if (shouldUpdateStatus()) {
            super.updateStatus(statusDetail == ThingStatusDetail.CONFIGURATION_PENDING ? ThingStatus.ONLINE
                    : ThingStatus.OFFLINE, statusDetail, description);
        }
    }'''
assert a in s; open(p,'w').write(s.replace(a,b)); print('patched')
