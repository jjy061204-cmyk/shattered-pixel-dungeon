/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (폭풍의 성 4성)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.MissileWeapon;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;
import java.util.ArrayList;

//폭풍 장궁 (4티어 활, 4성 뽑기 전용 · 폭풍의 성)
//손에 들고 있으면 '쏘기'로 화살을 날림(화살은 떨어지지 않음). 활대로 근접해서 치면 약함.
//화살이 맞으면 25% 확률로 돌풍이 불어 적을 1칸 밀어냄
public class TempestBow extends MeleeWeapon {

	public static final String AC_SHOOT = "SHOOT";
	public static final float GUST_CHANCE = 0.25f;

	{
		image = ItemSpriteSheet.TEMPEST_BOW;
		hitSound = Assets.Sounds.HIT;
		hitSoundPitch = 1.1f;

		tier = 4;
		bones = false;

		defaultAction = AC_SHOOT;
		usesTargeting = true;
	}

	//근접(활대로 후려침): 최대 10 + 강화당 1
	@Override
	public int max( int lvl ) {
		return 2 * (tier + 1) + lvl;
	}

	//화살: 4~16, 강화당 +1/+3
	public int arrowMin( int lvl ){
		return 4 + lvl;
	}

	public int arrowMax( int lvl ){
		return 16 + 3 * lvl;
	}

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		actions.add( AC_SHOOT );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );
		if (action.equals( AC_SHOOT )){
			if (!isEquipped( hero )){
				GLog.w( Messages.get( this, "equip_first" ) );
				return;
			}
			curUser = hero;
			curItem = this;
			GameScene.selectCell( shooter );
		}
	}

	@Override
	public int targetingPos( Hero user, int dst ) {
		return new Arrow().targetingPos( user, dst );
	}

	@Override
	public String info() {
		String info = super.info();
		int lvl = isIdentified() ? buffedLvl() : 0;
		info += "\n\n" + Messages.get( this, "arrow_stats", arrowMin( lvl ), arrowMax( lvl ) );
		return info;
	}

	private int arrowProc( Char attacker, Char defender, int damage ){
		damage = proc( attacker, defender, damage );
		if (masterForged){
			//역풍 장궁: 돌풍이 거꾸로 불어 두 칸 이상 떨어진 적을 1칸 끌어옴
			if (defender.isAlive() && Random.Float() < Gacha.luck( this, GUST_CHANCE )
					&& Dungeon.level.distance( defender.pos, attacker.pos ) >= 2){
				if (defender.sprite != null && defender.sprite.visible){
					defender.sprite.showStatus( 0xFF8080, Messages.get( this, "headwind" ) );
				}
				Ballistica pull = new Ballistica( defender.pos, attacker.pos, Ballistica.MAGIC_BOLT );
				if (pull.dist > 1) WandOfBlastWave.throwChar( defender, pull, 1, false, false, this );
			}
			return damage;
		}
		if (defender.isAlive() && Random.Float() < GUST_CHANCE){
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0x9FC8FF, Messages.get( this, "gust" ) );
			}
			Ballistica knock = new Ballistica( defender.pos, Ballistica.beyond( attacker.pos, defender.pos ), Ballistica.MAGIC_BOLT );
			if (knock.dist > 0) WandOfBlastWave.throwChar( defender, knock, 1, false, true, this );
		}
		return damage;
	}

	public class Arrow extends MissileWeapon {

		{
			image = ItemSpriteSheet.STORM_ARROW;
			hitSound = Assets.Sounds.HIT_ARROW;
			setID = 0;
		}

		@Override
		public ArrayList<String> actions( Hero hero ) {
			return new ArrayList<>();
		}

		@Override
		public String defaultAction() {
			return null;
		}

		@Override
		public int defaultQuantity() {
			return 1;
		}

		@Override
		public int damageRoll( Char owner ) {
			int lvl = TempestBow.this.buffedLvl();
			int dmg = Hero.heroDamageIntRange( arrowMin( lvl ), arrowMax( lvl ) );
			if (owner instanceof Hero){
				int exStr = ((Hero) owner).STR() - TempestBow.this.STRReq();
				if (exStr > 0) dmg += Hero.heroDamageIntRange( 0, exStr );
			}
			return dmg;
		}

		@Override
		public boolean hasEnchant( Class<? extends Enchantment> type, Char owner ) {
			return TempestBow.this.hasEnchant( type, owner );
		}

		@Override
		public int proc( Char attacker, Char defender, int damage ) {
			return arrowProc( attacker, defender, damage );
		}

		@Override
		public float delayFactor( Char user ) {
			return TempestBow.this.delayFactor( user );
		}

		@Override
		public int STRReq( int lvl ) {
			return TempestBow.this.STRReq();
		}

		@Override
		protected void onThrow( int cell ) {
			Char enemy = Actor.findChar( cell );
			if (enemy == null || enemy == curUser){
				parent = null;
				Splash.at( cell, 0xCC9FC8FF, 1 );
			} else if (!curUser.shoot( enemy, this )){
				Splash.at( cell, 0xCC9FC8FF, 1 );
			}
		}

		@Override
		public Item split( int amount ) {
			return null;
		}

		@Override
		public void throwSound() {
			Sample.INSTANCE.play( Assets.Sounds.ATK_SPIRITBOW, 1, Random.Float( 0.8f, 1.0f ) );
		}
	}

	private final CellSelector.Listener shooter = new CellSelector.Listener() {
		@Override
		public void onSelect( Integer target ) {
			if (target != null) new Arrow().cast( curUser, target );
		}
		@Override
		public String prompt() {
			return Messages.get( TempestBow.class, "prompt" );
		}
	};
}
