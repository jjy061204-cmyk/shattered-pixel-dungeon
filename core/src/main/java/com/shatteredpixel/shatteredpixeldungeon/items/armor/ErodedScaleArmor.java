/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 용의 뿔: 붉은 고룡이 쓰러지며 하나 남기는 합성 재료 (장검·특대검·화염 폭발의 마법 막대 가운데 하나에)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.armor;

import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

//모드: 침식된 미늘 갑옷 (5티어) — 미늘 갑옷 + 깊은 암흑의 뿌리. 때린 적에게 침식을 쌓음 (Armor.proc, 영웅 갑옷으로 옮겨도 이어짐: ClassArmor.eroded)
public class ErodedScaleArmor extends ScaleArmor {

	{
		image = ItemSpriteSheet.ERODED_SCALE_ARMOR;
		tier = 5;
	}

	@Override
	public int visualTier() {
		return 4;
	}

	@Override
	public boolean eroded() {
		return true;
	}

	//합성: 바탕 갑옷의 강화·각인·증강·인장을 그대로 물려받음
	public ErodedScaleArmor inherit( Armor armor ){
		level( armor.trueLevel() );
		augment = armor.augment;
		glyph = armor.glyph;
		glyphHardened = armor.glyphHardened;
		curseInfusionBonus = armor.curseInfusionBonus;
		masteryPotionBonus = armor.masteryPotionBonus;
		ghostGift = armor.ghostGift;
		mark = armor.mark;
		seal = armor.seal;
		return this;
	}
}
