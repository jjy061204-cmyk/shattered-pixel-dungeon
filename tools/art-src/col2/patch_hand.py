s=open('pix.py').read()
s=s.replace("""    ground_shadow(cv)
    cv.track = True""","""    ground_shadow(cv)
    bg0 = cv.img.copy()
    cv.track = True""")
anchor = "    out = (np.clip(img, 0, 1)*255).astype(np.uint8)\n    cv2.imwrite('pix_small.png'"
add = """    # 반지를 쥔 손은 직접 찍음
    bgq = quantize(grade(bg0), 64, None, 10)
    img[40:74, 226:246] = bgq[40:74, 226:246]
    HAND = [
        "....cGc.....",
        "...cgGgc....",
        "....KgK.....",
        "...KRWRK....",
        "..KR...rK...",
        "..KW...rK...",
        "..KRr.rrK...",
        "...KSrrK....",
        "..KLSKKSK...",
        "..KLSK.KSK..",
        ".KLLSK.KLSK.",
        ".KLSSK.KLSK.",
        ".KLSSKKKLSK.",
        ".KLLSSSSLSK.",
        ".KLLLSSSSSK.",
        ".KSLLLSSSsK.",
        ".KSLLLSSSsK.",
        ".KsSSSSSssK.",
        "..KsssssssK.",
    ]
    PAL = {'K': (20, 16, 28), 's': (150, 96, 74), 'S': (206, 150, 114), 'L': (240, 196, 158),
           'r': (110, 130, 170), 'R': (200, 216, 236), 'W': (250, 255, 255), 'g': (80, 210, 250), 'G': (210, 252, 255),
           'c': (120, 200, 235)}
    x0, y0 = 230, 74 - len(HAND)
    for j, row in enumerate(HAND):
        for i, ch in enumerate(row):
            if ch in PAL: img[y0+j, x0+i] = c(PAL[ch])
    for (gx, gy) in ((x0+1, y0+2), (x0+9, y0+1), (x0+10, y0+5), (x0, y0+6), (x0+6, y0-2), (x0+3, y0-1), (x0+11, y0+3)):
        img[gy, gx] = c((150, 225, 250))
"""
assert anchor in s
s=s.replace(anchor, add+anchor)
s=s.replace("cv.glow(x, y, r, colr, 0.45 if r < 60 else 0.3)","cv.glow(x, y, r, colr, 0.5 if r < 60 else 0.42)")
open('pix.py','w').write(s)
