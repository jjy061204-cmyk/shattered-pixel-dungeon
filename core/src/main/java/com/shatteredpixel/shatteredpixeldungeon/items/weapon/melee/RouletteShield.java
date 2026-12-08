/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 5성 전용 장비
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//룰렛 (5티어 큰 방패, 5성 뽑기 전용)
//룰렛판을 통째로 떼어 만든 방패. 큰 방패처럼 들고만 있어도 공격을 막아 줌 (방어 6 + 강화당 2).
//칠 때마다 판이 돔: 빨강(18/37) 적에게 불, 검정(18/37) 적을 4턴 약화, 초록 0(1/37) 피해 5배
public class RouletteShield extends MeleeWeapon {

	public static final float GREEN_MULT = 5f;
	public static final float WEAK_TURNS = 4f;

	{
		image = ItemSpriteSheet.ROULETTE_SHIELD;
		hitSound = Assets.Sounds.HIT_CRUSH;
		hitSoundPitch = 1f;

		tier = 5;
		bones = false;
	}

	@Override
	public int max( int lvl ) {
		return Math.round( 3f * (tier + 1) ) +   //18
				lvl * (tier - 1);                //+4
	}

	@Override
	public int defenseFactor( Char owner ) {
		return DRMax();
	}

	public int DRMax(){
		return DRMax( buffedLvl() );
	}

	public int DRMax( int lvl ){
		return 6 + 2 * lvl;
	}

	@Override
	public String statsInfo() {
		if (isIdentified()){
			return Messages.get( this, masterForged ? "master_stats" : "stats_desc", DRMax() );
		} else {
			return Messages.get( this, "typical_stats_desc", DRMax( 0 ) );
		}
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return super.proc( attacker, defender, ParallelGear.onHit( this, attacker, defender, damage ) );
		int spin = Random.Int( 37 );
		boolean seen = defender.sprite != null && defender.sprite.visible;
		if (spin == 0){
			damage = Math.round( damage * GREEN_MULT );
			if (seen){
				defender.sprite.showStatus( 0x5AE07A, Messages.get( this, "green" ) );
				defender.sprite.emitter().burst( Speck.factory( Speck.STAR ), 10 );
				PixelScene.shake( 1, 0.3f );
			}
			Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG );
			Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 0.9f );
		} else if (spin <= 18){
			Buff.affect( defender, Burning.class ).reignite( defender );
			if (seen) defender.sprite.showStatus( 0xFF5050, Messages.get( this, "red" ) );
		} else {
			Buff.prolong( defender, Weakness.class, WEAK_TURNS );
			if (seen) defender.sprite.showStatus( 0xC8C8D8, Messages.get( this, "black" ) );
		}
		return super.proc( attacker, defender, damage );
	}

	private static final ItemSprite.Glowing GOLDEN = new ItemSprite.Glowing( 0xFFD45A, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.glow( this, GOLDEN );
	}
}
