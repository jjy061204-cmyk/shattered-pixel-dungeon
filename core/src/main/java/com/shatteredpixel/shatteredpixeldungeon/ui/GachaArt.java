/*
 * Shattered Pixel Dungeon 모드: 뽑기 창 그림 조각 (interfaces/gacha.png)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.ui;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.watabou.noosa.Image;

//gacha.png 배치 (256x512)
// (0,0)~ 배너 그림 160x80 다섯 장을 Gacha.Banner 순서대로 세로로
//        (로열 카지노 · 골동품 경매 · 행운의 테이블 · 폭풍의 성 · 스팀펑크 공방)
// (160,0) 카드 뒷면, (182,0)/(204,0)/(226,0) 3·4·5성 카드 앞면 (22x30)
// (160,30) 카드 뒤 후광 30x38 (흰색, 별 색으로 물들임)
// (190,30) 큰 별 7x7 (5·4·3성), (190,37) 작은 별 5x5 (5·4·3성)
// (211,30) 칩 9x9, (220,30)/(231,30) 왼쪽·오른쪽 화살표 11x13
// (190,44) 쪽 점 (꺼짐 3x3, 켜짐 5x3)
// (160,68) 배너 이름표 리본 46x10 다섯 장 (배너 순서)
// (206,68) 둥근 후광 50x50 (흰색)
// (0,400)(0,480)(0,560) 어나더 마스터 전용 배너 3장(엔드리스 카지노·적뢰의 성·고대 기술 공방), (160,152~172) 그 이름표 리본
// (0,640)(0,720) 낡은 도서관·외계 기술, (0,800)(0,880) 마스터의 이차원 도서관·외계 함선 (그림 번호 8~11), 리본 (160,182~212)
// 그림 번호는 Gacha.Banner.art() — 이름표 리본도 같은 번호
// (160,120) 6성 카드 앞면 22x30, (182,120) 6성 큰 별 7x7, (189,120) 6성 작은 별 5x5 (어나더 캐릭터 마스터)
public class GachaArt {

	public static final int ART_W = 160;
	public static final int ART_H = 80;
	public static final int CARD_W = 22;
	public static final int CARD_H = 30;

	//보이는 너비만큼 가운데를 잘라 씀
	public static Image banner( int idx, int viewW ){
		int w = Math.min( ART_W, viewW );
		int left = (ART_W - w) / 2;
		return new Image( Assets.Interfaces.GACHA, left, idx * ART_H, w, ART_H );
	}

	public static Image cardBack(){
		return new Image( Assets.Interfaces.GACHA, 160, 0, CARD_W, CARD_H );
	}

	//배너별 카드 뒷면 (160,230)~ 4장씩 한 줄: Gacha.Banner 순서 일곱 장, 그다음 마스터판 일곱 장
	//로열 카지노 스페이드 · 골동품 경매 왕관 · 행운의 테이블(원래 뒷면) · 폭풍의 성 번개 · 스팀펑크 톱니 · 낡은 도서관 책 · 외계 기술 행성
	public static Image cardBack( com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha.Banner b, boolean master ){
		int i = b.ordinal() + (master ? 7 : 0);
		return new Image( Assets.Interfaces.GACHA, 160 + (i % 4) * CARD_W, 230 + (i / 4) * CARD_H, CARD_W, CARD_H );
	}

	public static Image cardFace( int stars ){
		if (stars >= 6) return new Image( Assets.Interfaces.GACHA, 160, 120, CARD_W, CARD_H );
		int s = Math.max( 3, Math.min( 5, stars ) );
		return new Image( Assets.Interfaces.GACHA, 182 + (s - 3) * CARD_W, 0, CARD_W, CARD_H );
	}

	public static Image cardGlow(){
		return new Image( Assets.Interfaces.GACHA, 160, 30, 30, 38 );
	}

	public static Image star( int stars, boolean big ){
		if (stars >= 6){
			if (big) return new Image( Assets.Interfaces.GACHA, 182, 120, 7, 7 );
			else     return new Image( Assets.Interfaces.GACHA, 189, 120, 5, 5 );
		}
		int s = Math.max( 3, Math.min( 5, stars ) );
		if (big) return new Image( Assets.Interfaces.GACHA, 190 + (5 - s) * 7, 30, 7, 7 );
		else     return new Image( Assets.Interfaces.GACHA, 190 + (5 - s) * 5, 37, 5, 5 );
	}

	public static Image chip(){
		return new Image( Assets.Interfaces.GACHA, 211, 30, 9, 9 );
	}

	public static Image arrow( boolean right ){
		return new Image( Assets.Interfaces.GACHA, right ? 231 : 220, 30, 11, 13 );
	}

	public static Image dot( boolean active ){
		return active ? new Image( Assets.Interfaces.GACHA, 194, 44, 5, 3 )
				: new Image( Assets.Interfaces.GACHA, 190, 44, 3, 3 );
	}

	public static Image ribbon( int idx ){
		//5~7: 어나더 마스터 전용 테마 배너의 이름표
		if (idx >= 5) return new Image( Assets.Interfaces.GACHA, 160, 152 + (idx - 5) * 10, 46, 10 );
		return new Image( Assets.Interfaces.GACHA, 160, 68 + idx * 10, 46, 10 );
	}

	public static Image halo(){
		return new Image( Assets.Interfaces.GACHA, 206, 68, 50, 50 );
	}
}
