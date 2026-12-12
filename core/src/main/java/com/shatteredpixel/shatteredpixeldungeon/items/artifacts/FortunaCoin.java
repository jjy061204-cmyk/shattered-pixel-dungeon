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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//포르투나의 금화 (전설 유물, 마스터의 6성 · 골동품 경매)
//행운의 여신의 별이 새겨진 커다란 금화. 처음부터 +10으로 나오며 더 강화되지 않음.
//12-13 개편 — 6성에 맞게 강하고 단순하게: 무슨 일이 있을 때마다 동전을 던짐
// - 공격이 맞을 때마다 동전: 앞면이면 그 공격의 피해 2배
// - 피해를 받을 때마다 동전: 앞면이면 받는 피해 절반 (독·불 같은 지속 피해와 배고픔은 빼고)
// - 앞면 확률 50% (돌파 단계마다 +10%, 최대 75%). 뒷면이면 아무 일도 없음
public class FortunaCoin extends Artifact {

	public static final float HEADS = 0.50f;
	public static final float MAX_HEADS = 0.75f;
	public static final float ATTACK_MULT = 2f;
	public static final float TAKEN_MULT = 0.5f;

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

	public static float headsChance( FortunaCoin coin ){
		return Math.min( MAX_HEADS, Gacha.luck( coin, HEADS ) );
	}

	private static boolean heads( Fortune f ){
		return Random.Float() < headsChance( f.coin() );
	}

	//영웅의 공격이 맞았을 때 (Hero.attackProc): 앞면이면 피해 2배
	public static int onHeroAttack( Hero hero, Char enemy, int damage ){
		Fortune f = active( hero );
		if (f == null || enemy == null || !enemy.isAlive() || damage <= 0) return damage;
		if (!heads( f )) return damage;
		if (enemy.sprite != null && enemy.sprite.visible){
			enemy.sprite.showStatus( 0xFFD45A, Messages.get( FortunaCoin.class, "heads_atk" ) );
			CellEmitter.center( enemy.pos ).burst( Speck.factory( Speck.COIN ), 8 );
		}
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 0.8f, 1.3f );
		return Math.round( damage * ATTACK_MULT );
	}

	//영웅이 피해를 받을 때 (Hero.damage): 앞면이면 절반
	public static int onHeroDamaged( Hero hero, int dmg, Object src ){
		if (dmg <= 0 || src instanceof Buff) return dmg;
		Fortune f = active( hero );
		if (f == null || !heads( f )) return dmg;
		if (hero.sprite != null && hero.sprite.visible){
			hero.sprite.showStatus( 0xFFD45A, Messages.get( FortunaCoin.class, "heads_def" ) );
			hero.sprite.emitter().burst( Speck.factory( Speck.COIN ), 6 );
		}
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 0.7f, 1.5f );
		return Math.max( 1, Math.round( dmg * TAKEN_MULT ) );
	}

	@Override
	public String desc() {
		String desc = Messages.get( this, "desc", Math.round( headsChance( this ) * 100 ) );
		if (isEquipped( Dungeon.hero )){
			desc += "\n\n" + (cursed ? Messages.get( this, "desc_cursed" ) : Messages.get( this, "desc_worn" ));
		}
		return desc + Gacha.breakNote( this );
	}

	@Override
	public ItemSprite.Glowing glowing() {
		return Gacha.LEGEND_GLOW;
	}

	public class Fortune extends ArtifactBuff {
		public FortunaCoin coin(){
			return FortunaCoin.this;
		}
	}
}
