/*
 * Shattered Pixel Dungeon 모드: 마스터의 6성 전설 장비 (골동품 경매)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.artifacts;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//포르투나의 금화 (전설 유물, 마스터의 6성 · 골동품 경매)
//행운의 여신의 옆얼굴이 새겨진 커다란 금화. 처음부터 +10으로 나오며 더 강화되지 않음.
// - 적의 공격을 받을 때 15% 확률로 '앞면': 그 공격을 없앰
// - 공격할 때 15% 확률로 '뒷면': 피해 2배
public class FortunaCoin extends Artifact {

	public static final float HEADS = 0.15f;
	public static final float TAILS = 0.15f;

	{
		image = ItemSpriteSheet.FORTUNA_COIN;
		levelCap = 10;
		bones = false;
		unique = true;
	}

	@Override
	protected ArtifactBuff passiveBuff() {
		return new Fortune();
	}

	private static Fortune active( Hero hero ){
		if (hero == null) return null;
		Fortune f = hero.buff( Fortune.class );
		return (f == null || f.isCursed()) ? null : f;
	}

	private static float scale( Fortune f ){
		return f.itemLevel() / 10f;
	}

	//영웅이 공격을 받을 때 (Hero.defenseProc)
	public static int onHeroDefend( Hero hero, Char enemy, int damage ){
		Fortune f = active( hero );
		if (f == null || damage <= 0) return damage;
		if (Random.Float() < HEADS * scale( f )){
			if (hero.sprite != null){
				hero.sprite.showStatus( 0xFFD45A, Messages.get( FortunaCoin.class, "heads" ) );
				hero.sprite.emitter().burst( Speck.factory( Speck.COIN ), 6 );
			}
			Sample.INSTANCE.play( Assets.Sounds.GOLD, 0.8f, 1.4f );
			return 0;
		}
		return damage;
	}

	//영웅이 공격할 때 (Hero.attackProc)
	public static int onHeroAttack( Hero hero, Char enemy, int damage ){
		Fortune f = active( hero );
		if (f == null || damage <= 0) return damage;
		if (Random.Float() < TAILS * scale( f )){
			if (enemy.sprite != null && enemy.sprite.visible){
				enemy.sprite.showStatus( 0xFF6AD8, Messages.get( FortunaCoin.class, "tails" ) );
			}
			Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 1f, 1.1f );
			return damage * 2;
		}
		return damage;
	}

	@Override
	public String desc() {
		String desc = Messages.get( this, "desc" );
		if (isEquipped( Dungeon.hero )){
			desc += "\n\n" + (cursed ? Messages.get( this, "desc_cursed" ) : Messages.get( this, "desc_worn" ));
		}
		return desc;
	}

	@Override
	public ItemSprite.Glowing glowing() {
		return Gacha.LEGEND_GLOW;
	}

	public class Fortune extends ArtifactBuff {
	}
}
