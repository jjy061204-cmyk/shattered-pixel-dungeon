import json
d = json.load(open('/home/claude/work/city/city.json'))
def chunks(s, n=200):
    return ' +\n\t\t\t'.join('"' + s[i:i+n] + '"' for i in range(0, len(s), n))
ter = ',\n'.join('\t\t"' + r + '"' for r in d['ter'])
keys = ', '.join('"' + k + '"' for k in d['keys'])
vx = ', '.join(str(v[0]) for v in d['vendors']); vy = ', '.join(str(v[1]) for v in d['vendors'])
vt = ', '.join('"' + v[2] + '"' for v in d['vendors'])
src = f'''/*
 * Shattered Pixel Dungeon 모드: 현대 세계 도시 그림 자료 (자동 생성 파일)
 * /home/claude/work/city/city.py 로 만듦. 손으로 고치지 말 것.
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.levels;

//도시 바깥은 한 장의 그림처럼 그린 뒤 16x16 칸으로 잘라 둠
//- GROUND: 바닥 (보도블록, 도로, 잔디, 연못...)  modern_ground.png
//- BASE: 기물 아래쪽 (캐릭터보다 아래)          modern_city.png
//- TOP: 기물 위쪽 (나무 잎, 가로등 머리, 천막 지붕, 줄전구. 캐릭터보다 위) modern_city_top.png
//- KEY: 칸마다 기물 이름 번호 (KEYS), 없으면 -1
//지형 글자: # 벽, . 가게 안, s 간판 벽, + 문, _ 바깥 바닥, o 막힌 기물, @ 도착 지점
public class ModernCityData {{

	public static final int W = {d['W']}, H = {d['H']};

	public static final String[] TER = {{
{ter}
	}};

	public static final String[] KEYS = {{ {keys} }};

	public static final int[] VENDOR_X = {{ {vx} }};
	public static final int[] VENDOR_Y = {{ {vy} }};
	public static final String[] VENDOR_TYPE = {{ {vt} }};

	private static final String GROUND =
			{chunks(d['ground'])};
	private static final String BASE =
			{chunks(d['base'])};
	private static final String TOP =
			{chunks(d['top'])};
	private static final String KEY =
			{chunks(d['key'])};

	private static final String AL = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";

	private static int[] decode( String s ){{
		int[] out = new int[s.length() / 2];
		for (int i = 0; i < out.length; i++){{
			char a = s.charAt( i * 2 ), b = s.charAt( i * 2 + 1 );
			out[i] = a == '-' ? -1 : AL.indexOf( a ) * 64 + AL.indexOf( b );
		}}
		return out;
	}}

	//한 번 풀어 둔 것을 계속 씀 (읽기 전용)
	private static int[] g, b, t, k;
	public static int[] ground(){{ if (g == null) g = decode( GROUND ); return g; }}
	public static int[] base(){{ if (b == null) b = decode( BASE ); return b; }}
	public static int[] top(){{ if (t == null) t = decode( TOP ); return t; }}
	public static int[] keys(){{ if (k == null) k = decode( KEY ); return k; }}
}}
'''
open('/home/claude/shattered-pixel-dungeon/core/src/main/java/com/shatteredpixel/shatteredpixeldungeon/levels/ModernCityData.java', 'w').write(src)
print(len(src))
