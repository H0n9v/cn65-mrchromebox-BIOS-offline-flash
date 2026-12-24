iso='/Users/imac/WorkBuddy/2026-12-24-17-53-14/ubuntu-iso/ubuntu-26.04.1-desktop-amd64.iso'
dev='/dev/rdisk2'
with open(iso,'rb') as a, open(dev,'rb') as b:
    for off in [0, 512*64, 1024*1024, 100*1024*1024, 1000*1024*1024, 6000*1024*1024, 6482409472-1024]:
        a.seek(off); b.seek(off)
        x=a.read(1024); y=b.read(1024)
        print(f'offset {off}: {"MATCH" if x==y else "MISMATCH"}')
