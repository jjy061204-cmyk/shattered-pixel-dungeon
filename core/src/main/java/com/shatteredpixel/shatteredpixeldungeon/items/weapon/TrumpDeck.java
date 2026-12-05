/*
 * Shattered Pixel Dungeon 모드: 도박사의 고유 아이템 '트럼프 덱'
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.MissileWeapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

import java.util.ArrayList;

//도박사의 고유 아이템. 영혼의 활처럼 장착하지 않고 쓰는 원거리 무기
// - 던질 때마다 54장(숫자 52장 + 조커 2장)에서 한 장을 뽑아 그 숫자만큼 피해: A=1 … K=13, 조커=26
// - 피해의 크기는 영웅 레벨에 따라 커지고, 평균은 영혼의 활보다 약 12% 높음 (대신 들쭉날쭉)
// - 강화 주문서로 따로 강화 가능 (레벨과 별개, 한 단계마다 카드 숫자당 +0.2)
// - 액체 금속으로 +3까지 강화 가능: 신비한 송진의 지팡이 강화와 같은 방식
//   (단계마다 15·30·45개, 강화 주문서 같은 다른 강화가 들어오면 액체 금속 강화를 덮어씀)
public class TrumpDeck extends Weapon {

	public static final String AC_DRAW = "DRAW";

	//액체 금속으로 올린 강화 (+3까지, 다른 강화가 들어오면 하나씩 덮어씀)
	public int metalBonus = 0;
	public static final int METAL_CAP = 3;

	{
		image = ItemSpriteSheet.TRUMP_DECK;

		defaultAction = AC_DRAW;
		usesTargeting = true;

		unique = true;
		bones = false;
	}

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		actions.remove( AC_EQUIP );
		actions.add( AC_DRAW );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );
		if (action.equals( AC_DRAW )) {
			curUser = hero;
			curItem = this;
			GameScene.selectCell( thrower );
		}
	}

	//── 피해 ──

	//카드 숫자 1당 피해. 영혼의 활 평균 (3.5 + 0.3×레벨)의 1.12배를 카드 평균(7.7)으로 나눔
	public float unit( int lvl ){
		int hl = Dungeon.hero == null ? 1 : Dungeon.hero.lvl;
		return (3.5f + 0.3f * hl) * 1.12f / 7.7f + 0.2f * lvl;
	}

	@Override
	public int STRReq( int lvl ) {
		return STRReq( 1, lvl );
	}

	@Override
	public int min( int lvl ) {
		return Math.max( 1, Math.round( unit( lvl ) ) );
	}

	//숫자 카드의 최대(K). 조커는 그 두 배
	@Override
	public int max( int lvl ) {
		return Math.max( 1, Math.round( 13 * unit( lvl ) ) );
	}

	public int jokerDmg(){
		return Math.max( 1, Math.round( 26 * unit( buffedLvl() ) ) );
	}

	//마지막에 뽑은 카드 (맞은 적 머리 위에 띄움)
	private transient int lastRank = 0;
	private transient int lastSuit = 0;

	@Override
	public int damageRoll( Char owner ) {
		int c = Random.Int( 54 );
		int rank;
		if (c >= 52){
			rank = 26;
			lastSuit = -1;
		} else {
			rank = c % 13 + 1;
			lastSuit = c / 13;
		}
		lastRank = rank;
		int damage = Math.max( 1, Math.round( rank * unit( buffedLvl() ) ) );
		damage = augment.damageFactor( damage );
		if (owner instanceof Hero) {
			int exStr = ((Hero) owner).STR() - STRReq();
			if (exStr > 0) damage += Hero.heroDamageIntRange( 0, exStr );
		}
		return damage;
	}

	private static final String[] RANKS = {"", "A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"};

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		if (lastRank > 0 && defender.sprite != null && defender.sprite.visible){
			if (lastSuit < 0){
				defender.sprite.showStatus( 0xFF66CC, Messages.get( TrumpDeck.class, "joker" ) );
			} else {
				//하트·다이아는 빨강, 스페이드·클로버는 흰색
				int col = (lastSuit == 1 || lastSuit == 2) ? 0xFF5555 : 0xEEEEEE;
				defender.sprite.showStatus( col, RANKS[lastRank] );
			}
		}
		lastRank = 0;
		return super.proc( attacker, defender, damage );
	}

	//── 강화 ──

	@Override
	public int level() {
		return super.level() + metalBonus;
	}

	@Override
	public Item upgrade( boolean enchant ) {
		super.upgrade( enchant );
		if (metalBonus > 0) metalBonus--;
		updateQuickslot();
		return this;
	}

	//액체 금속으로 한 단계 올리는 데 드는 양 (지금 +0/+1/+2 → 15/30/45)
	public int metalCost(){
		return 15 * (level() + 1);
	}

	public boolean metalUpgradable(){
		return level() < METAL_CAP;
	}

	public void applyMetal(){
		metalBonus++;
		updateQuickslot();
	}

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		if (g != null || metalBonus == 0) return g;
		return new ItemSprite.Glowing( 0xFFFFFF, 1f / metalBonus );
	}

	@Override
	public String info() {
		String info = desc();

		info += "\n\n" + Messages.get( TrumpDeck.class, "stats",
				Math.round( augment.damageFactor( min() ) ),
				Math.round( augment.damageFactor( max() ) ),
				Math.round( augment.damageFactor( jokerDmg() ) ),
				STRReq() );

		if (STRReq() > Dungeon.hero.STR()) {
			info += " " + Messages.get( Weapon.class, "too_heavy" );
		} else if (Dungeon.hero.STR() > STRReq()){
			info += " " + Messages.get( Weapon.class, "excess_str", Dungeon.hero.STR() - STRReq() );
		}

		switch (augment) {
			case SPEED: info += "\n\n" + Messages.get( Weapon.class, "faster" ); break;
			case DAMAGE: info += "\n\n" + Messages.get( Weapon.class, "stronger" ); break;
			case NONE:
		}

		if (enchantment != null && (cursedKnown || !enchantment.curse())){
			info += "\n\n" + Messages.capitalize( Messages.get( Weapon.class, "enchanted", enchantment.name() ) );
			if (enchantHardened) info += " " + Messages.get( Weapon.class, "enchant_hardened" );
			info += " " + enchantment.desc();
		} else if (enchantHardened){
			info += "\n\n" + Messages.get( Weapon.class, "hardened_no_enchant" );
		}

		if (cursedKnown && cursed) {
			info += "\n\n" + Messages.get( Weapon.class, "cursed" );
		}

		info += "\n\n" + Messages.get( MissileWeapon.class, "distance" );
		return info;
	}

	@Override
	public int targetingPos( Hero user, int dst ) {
		return new TrumpCard().targetingPos( user, dst );
	}

	@Override
	public int value() {
		return 0;
	}

	private static final String METAL_BONUS = "metal_bonus";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( METAL_BONUS, metalBonus );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		metalBonus = bundle.getInt( METAL_BONUS );
	}

	//── 날아가는 카드 ──

	public class TrumpCard extends MissileWeapon {

		{
			image = ItemSpriteSheet.POKER_CARD;
			hitSound = Assets.Sounds.HIT_SLASH;
			hitSoundPitch = 1.4f;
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
			return TrumpDeck.this.damageRoll( owner );
		}

		@Override
		public boolean hasEnchant( Class<? extends Enchantment> type, Char owner ) {
			return TrumpDeck.this.hasEnchant( type, owner );
		}

		@Override
		public int proc( Char attacker, Char defender, int damage ) {
			return TrumpDeck.this.proc( attacker, defender, damage );
		}

		@Override
		public float delayFactor( Char user ) {
			return TrumpDeck.this.delayFactor( user );
		}

		@Override
		public int STRReq( int lvl ) {
			return TrumpDeck.this.STRReq();
		}

		@Override
		protected void onThrow( int cell ) {
			Char enemy = Actor.findChar( cell );
			if (enemy == null || enemy == curUser) {
				parent = null;
				Splash.at( cell, 0xCCEEEEEE, 1 );
			} else {
				if (!curUser.shoot( enemy, this )) {
					Splash.at( cell, 0xCCEEEEEE, 1 );
				}
			}
		}

		@Override
		public Item split( int amount ) {
			return null;
		}

		@Override
		public void throwSound() {
			Sample.INSTANCE.play( Assets.Sounds.MISS, 1, Random.Float( 1.3f, 1.6f ) );
		}
	}

	private final CellSelector.Listener thrower = new CellSelector.Listener() {
		@Override
		public void onSelect( Integer target ) {
			if (target != null) {
				new TrumpCard().cast( curUser, target );
			}
		}
		@Override
		public String prompt() {
			return Messages.get( TrumpDeck.class, "prompt" );
		}
	};
}
