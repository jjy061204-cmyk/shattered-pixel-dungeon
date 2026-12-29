/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 액체 황금으로 도금한 유물의 그림 (sprites/items_gilt.png). tools/art-src/collector/gold.py가 만드는 파일 — 직접 고치지 말 것
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

public class GiltSheet {

	//도금한 그림의 번호 = BASE + 원래 그림 번호
	public static final int BASE = 1 << 20;

	private static final int[] LOOK = {
			ItemSpriteSheet.ARTIFACT_CLOAK,
			ItemSpriteSheet.ARTIFACT_ARMBAND,
			ItemSpriteSheet.ARTIFACT_CAPE,
			ItemSpriteSheet.ARTIFACT_TALISMAN,
			ItemSpriteSheet.ARTIFACT_HOURGLASS,
			ItemSpriteSheet.ARTIFACT_TOOLKIT,
			ItemSpriteSheet.ARTIFACT_SPELLBOOK,
			ItemSpriteSheet.ARTIFACT_BEACON,
			ItemSpriteSheet.ARTIFACT_CHAINS,
			ItemSpriteSheet.ARTIFACT_HORN1,
			ItemSpriteSheet.ARTIFACT_HORN2,
			ItemSpriteSheet.ARTIFACT_HORN3,
			ItemSpriteSheet.ARTIFACT_HORN4,
			ItemSpriteSheet.ARTIFACT_CHALICE1,
			ItemSpriteSheet.ARTIFACT_CHALICE2,
			ItemSpriteSheet.ARTIFACT_CHALICE3,
			ItemSpriteSheet.ARTIFACT_SANDALS,
			ItemSpriteSheet.ARTIFACT_SHOES,
			ItemSpriteSheet.ARTIFACT_BOOTS,
			ItemSpriteSheet.ARTIFACT_GREAVES,
			ItemSpriteSheet.ARTIFACT_ROSE1,
			ItemSpriteSheet.ARTIFACT_ROSE2,
			ItemSpriteSheet.ARTIFACT_ROSE3,
			ItemSpriteSheet.ARTIFACT_TOME,
			ItemSpriteSheet.ARTIFACT_KEY,
			ItemSpriteSheet.ARTIFACT_LANTERN,
			ItemSpriteSheet.ARTIFACT_LANTERN_LIT,
			ItemSpriteSheet.ARTIFACT_CONTRACT,
			ItemSpriteSheet.ARTIFACT_CONTRACT_LIT,
			ItemSpriteSheet.CLOCKWORK_EXOSKELETON,
			ItemSpriteSheet.FORTUNA_COIN,
			ItemSpriteSheet.CRIMSON_GRAIL,
			ItemSpriteSheet.GAMBLER_DECK,
	};

	private static int slot( int look ){
		for (int i = 0; i < LOOK.length; i++) if (LOOK[i] == look) return i;
		return -1;
	}

	//그 그림을 도금한 것 (도금한 그림이 없으면 그대로)
	public static int of( int look ){ return slot( look ) >= 0 ? BASE + look : look; }

	public static boolean has( int image ){ return image >= BASE && slot( image - BASE ) >= 0; }

	public static int plain( int image ){ return image - BASE; }

	public static int x( int image ){ return slot( image - BASE ) % 8 * 16; }
	public static int y( int image ){ return slot( image - BASE ) / 8 * 16; }
}
