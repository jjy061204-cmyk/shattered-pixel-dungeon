import sys
sys.argv=['x']
exec(open('mobgen.py').read().split("bat(); brute(); shaman(); spinner(); dm200()")[0])
src = Image.open(A + 'dm300.png').convert('RGBA')
fw, fh, nfw, nfh, OX, OY = 25, 22, 25, 26, 0, 4
im, per = pad_sheet(src, fw, fh, nfw, nfh, OX, OY)
rows = im.height // nfh
for i in range(per * rows):
    fx, fy = (i % per) * nfw, (i // per) * nfh
    sub = im.crop((fx, fy, fx + nfw, fy + nfh)); spx = sub.load()
    rust = set(); body = set()
    for y in range(nfh):
        for x in range(nfw):
            p = spx[x, y]
            if not p[3]: continue
            body.add((x, y))
            if p[:3] == (0xff, 0xff, 0x66): spx[x, y] = B[0]; continue
            if p[0] - p[2] > 14 and p[0] > 60 and p[:3] != (0xff, 0x66, 0x66):
                rust.add((x, y)); spx[x, y] = ramp(B, lum(p), 50, 215, 1, 4)
    facet(sub, rust, B, kmin=1)
    if body:
        top = min(y for (x, y) in body)
        xs = sorted(x for (x, y) in body if y == top)
        x0 = xs[0]
        # 덮개를 뚫고 솟은 수정 무리 (원작 수정 그림체): 큰 기둥 + 작은 기둥 + 곁가지
        slant(spx, x0 + 1, top + 1, -1, 3, B, nfw, nfh)
        prism(spx, x0 + 2, top, 5, 3, B, nfw, nfh)
        prism(spx, x0 + 5, top, 7, 4, B, nfw, nfh)
        prism(spx, x0 + 9, top, 4, 3, B, nfw, nfh)
        slant(spx, x0 + 12, top, 1, 3, B, nfw, nfh)
    im.paste(sub, (fx, fy))
im.save(OUT + 'crystal_dm300.png')
pv = im.crop((0, 0, nfw * 8, nfh * 2)).resize((nfw * 8 * 6, nfh * 2 * 6), Image.NEAREST)
bg = Image.new('RGBA', pv.size, (44, 41, 39, 255)); bg.alpha_composite(pv); bg.save('/home/claude/work/cmob/dm300_crystal_v.png')
print(per, rows)
