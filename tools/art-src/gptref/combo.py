exec(open('make.py').read().split('# ─────────────── 참고 1')[0])
def sheet(name, rows_spec):
    # rows_spec: list of (K, items, is_obj) ; 자주색 바탕, 가운데 정렬, 칸 사이 4픽셀(확대 기준) 여백
    W, H = 1536, 1024
    gap = 48
    heights = [(32 if o else 16) * K for K, items, o in rows_spec]
    total = sum(heights) + gap * (len(rows_spec) - 1)
    y = (H - total) // 2
    im = Image.new('RGBA', (W, H), MAG)
    for (K, items, o), h in zip(rows_spec, heights):
        w = 16 * K; rw = len(items) * w + (len(items) - 1) * gap
        x = (W - rw) // 2
        for s in items:
            if s is not None:
                im.alpha_composite(up(on(obj(*s) if o else t(s), MAG), K), (x, y))
            x += w + gap
        y += h + gap
    im.save(OUT + name)
sheet('통합A_벽면_바닥시설.png', [(12, [80, 96, 84, 100, 88], False), (12, [92, 108, 16, 22, 17], False), (12, [18, 19, 20], False)])
sheet('통합B_바닥_사물.png', [(10, [0, 6, 12, 1, 7, 2], False), (10, [8, 4, 10, 25, 26, 27], False),
      (10, [(122, 234), (125, 237), (123, 235), (126, 238), (128, 240), (129, 241), (121, 233)], True)])
