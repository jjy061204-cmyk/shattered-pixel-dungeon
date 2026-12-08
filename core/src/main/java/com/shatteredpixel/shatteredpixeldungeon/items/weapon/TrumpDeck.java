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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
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

//도박사의 고유 아이템. 영혼의 활처럼 장착하지 않고 쓰는 원거리 무기 (적에게만, 자신에겐 못 던짐)
// - 던질 때마다 54장(숫자 52장 + 조커 2장)에서 한 장을 뽑아 그 숫자만큼 피해: A=1 … K=13, 조커=26
// - 영웅 레벨로는 강해지지 않음. 강화로만 강해짐 (한 단계마다 카드 숫자당 +0.2)
// - 트럼프 카드 효과 (아르카나보다 훨씬 약함):
//   A는 반반 확률로 1 또는 11 / J 현기증 2턴 / Q 매혹 2턴 / K 약화 3턴 / 조커는 J·Q·K 효과 중 하나
//   바로 전에 던진 카드와 숫자가 같으면 '페어'로 피해 1.5배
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

	//카드 숫자 1당 피해. 영웅 레벨과 상관없이 +0에서 0.55 (평균 약 4.3), 강화 한 단계마다 +0.2 (평균 약 +1.5)
	public float unit( int lvl ){
		return 0.55f + 0.2f * lvl;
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

	//마지막에 뽑은 카드 (맞은 적 머리 위에 띄우고 효과를 냄)
	private transient int lastRank = 0;
	private transient int lastSuit = 0;
	private transient boolean lastPair = false;
	private transient boolean lastAce11 = false;
	//바로 전에 던진 카드의 숫자 (페어 판정, 저장됨)
	private int prevRank = 0;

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
		lastPair = rank <= 13 && rank == prevRank;
		prevRank = rank;
		//모드: 도박사 손기술 (A가 11일 확률 50 → 75/100%)
		lastAce11 = rank == 1 && Random.Float() < com.shatteredpixel.shatteredpixeldungeon.actors.hero.GamblerTalents.aceHighChance( owner );
		float pts = lastAce11 ? 11 : rank;
		//모드: 도박사 판돈 올리기 (다음 카드 숫자 +3/+5)
		pts += com.shatteredpixel.shatteredpixeldungeon.actors.hero.GamblerTalents.takeStakes( owner );
		if (lastPair) pts *= 1.5f;
		int damage = Math.max( 1, Math.round( pts * unit( buffedLvl() ) ) );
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
		if (lastRank > 0 && defender != attacker && defender.isAlive()){
			boolean seen = defender.sprite != null && defender.sprite.visible;
			if (seen){
				if (lastSuit < 0){
					defender.sprite.showStatus( 0xFF66CC, Messages.get( TrumpDeck.class, "joker" ) );
				} else {
					//하트·다이아는 빨강, 스페이드·클로버는 흰색
					int col = (lastSuit == 1 || lastSuit == 2) ? 0xFF5555 : 0xEEEEEE;
					defender.sprite.showStatus( col, lastAce11 ? "A=11" : RANKS[lastRank] );
				}
				if (lastPair) defender.sprite.showStatus( 0xFFDD55, Messages.get( TrumpDeck.class, "pair" ) );
			}
			//그림 카드 효과 (조커는 셋 중 하나)
			int face = lastRank;
			if (face == 26) face = 11 + Random.Int( 3 );
			switch (face){
				case 11: Buff.prolong( defender, Vertigo.class, 2f ); break;
				case 12: {
					Charm ch = Buff.affect( defender, Charm.class, 2f );
					ch.object = attacker.id();
					ch.ignoreNextHit = true;   //이번에 맞은 카드로 바로 풀리지 않게
					break;
				}
				case 13: Buff.prolong( defender, Weakness.class, 3f ); break;
			}
		}
		//모드: 도박사 첫 패 (처음 맞히는 적에게는 페어)
		if (lastRank > 0 && defender != attacker) damage = com.shatteredpixel.shatteredpixeldungeon.actors.hero.GamblerTalents.onTrumpHit( attacker, defender, damage, lastPair );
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
	private static final String PREV_RANK = "prev_rank";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( METAL_BONUS, metalBonus );
		bundle.put( PREV_RANK, prevRank );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		metalBonus = bundle.getInt( METAL_BONUS );
		prevRank = bundle.getInt( PREV_RANK );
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
			//자신에게는 던질 수 없음
			if (target != null && target != curUser.pos) {
				new TrumpCard().cast( curUser, target );
			}
		}
		@Override
		public String prompt() {
			return Messages.get( TrumpDeck.class, "prompt" );
		}
	};
}
