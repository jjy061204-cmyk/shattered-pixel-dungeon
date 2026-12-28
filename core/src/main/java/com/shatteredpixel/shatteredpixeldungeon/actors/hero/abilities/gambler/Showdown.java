/*
 * Shattered Pixel Dungeon 모드: 도박사 갑옷 기술 '쇼다운' (12-29, 사용자 요청 — 룰렛 말고 다른 것)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.GamblerTalents;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.TrumpDeck;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.MissileSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndShowdown;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Callback;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;

//카드 다섯 장을 받아 원하는 만큼 한 번 바꾸고, 완성한 족보로 보이는 적을 모두 때림 (WndShowdown)
//승부를 가른 카드의 문양이 덤으로 붙음: ♠ 출혈 · ♥ 회복 · ♦ 금화 · ♣ 속박
public class Showdown extends ArmorAbility {

	{
		baseChargeUse = 35f;
	}

	public static final int REACH = 6;
	public static final int SPADE = 0, HEART = 1, DIAMOND = 2, CLUB = 3;

	//족보: 피해 최소·최대
	public enum Rank {
		HIGH( 10, 16 ), PAIR( 15, 23 ), TWO_PAIR( 21, 31 ), TRIPLE( 27, 39 ), STRAIGHT( 34, 48 ), FLUSH( 38, 54 ),
		FULL_HOUSE( 44, 62 ), FOUR( 66, 90 ), STRAIGHT_FLUSH( 110, 140 );

		public final int min, max;
		Rank( int min, int max ){ this.min = min; this.max = max; }

		public String title(){ return Messages.get( Showdown.class, "rank_" + name().toLowerCase( java.util.Locale.ENGLISH ) ); }
	}

	//카드 한 장: 숫자 1(A)~13(K)과 문양
	public static class Card {
		public final int number, suit;
		public Card( int number, int suit ){ this.number = number; this.suit = suit; }
		int high(){ return number == 1 ? 14 : number; }
		public boolean red(){ return suit == HEART || suit == DIAMOND; }
	}

	public static class Hand {
		public Rank rank = Rank.HIGH;
		public Card key;                                  //승부를 가른 카드 (족보를 이룬 가장 높은 카드)
		public ArrayList<Card> made = new ArrayList<>();  //족보를 이룬 카드들
	}

	public static Hand judge( Card[] cards ){
		Hand h = new Hand();
		int[] n = new int[15];
		boolean flush = true;
		for (Card c : cards){
			n[c.high()]++;
			if (c.suit != cards[0].suit) flush = false;
		}
		int[] v = new int[5];
		for (int i = 0; i < 5; i++) v[i] = cards[i].high();
		Arrays.sort( v );
		boolean straight = true;
		for (int i = 1; i < 5; i++) if (v[i] != v[i - 1] + 1) straight = false;
		//A-2-3-4-5
		if (v[0] == 2 && v[1] == 3 && v[2] == 4 && v[3] == 5 && v[4] == 14) straight = true;

		int four = 0, three = 0, pairs = 0;
		for (int c : n){
			if (c == 4) four++;
			else if (c == 3) three++;
			else if (c == 2) pairs++;
		}
		int need = 1;
		if (straight && flush)            h.rank = Rank.STRAIGHT_FLUSH;
		else if (four > 0)                { h.rank = Rank.FOUR; need = 4; }
		else if (three > 0 && pairs > 0)  h.rank = Rank.FULL_HOUSE;
		else if (flush)                   h.rank = Rank.FLUSH;
		else if (straight)                h.rank = Rank.STRAIGHT;
		else if (three > 0)               { h.rank = Rank.TRIPLE; need = 3; }
		else if (pairs > 0)               { h.rank = pairs > 1 ? Rank.TWO_PAIR : Rank.PAIR; need = 2; }

		for (Card c : cards) if (n[c.high()] >= need) h.made.add( c );
		for (Card c : h.made) if (h.key == null || c.high() > h.key.high()) h.key = c;
		if (h.rank == Rank.HIGH){
			h.made.clear();
			h.made.add( h.key );
		}
		return h;
	}

	//쉰두 장을 섞은 한 벌. 밑장빼기가 통하면 처음 다섯 장에 페어 하나를 심어 둠
	public static ArrayList<Card> deck( Hero hero ){
		ArrayList<Card> d = new ArrayList<>();
		for (int s = 0; s < 4; s++) for (int i = 1; i <= 13; i++) d.add( new Card( i, s ) );
		Collections.shuffle( d, new java.util.Random( Random.Long() ) );
		if (Random.Float() < 0.25f * hero.pointsInTalent( Talent.BOTTOM_DEAL )){
			Card first = d.get( 0 );
			for (int i = 1; i < d.size(); i++){
				if (d.get( i ).number != first.number) continue;
				if (i >= 5) Collections.swap( d, i, 1 + Random.Int( 4 ) );
				break;
			}
		}
		return d;
	}

	//때릴 적: 6타일 안에 보이는 적
	public static ArrayList<Mob> targets( Hero hero ){
		ArrayList<Mob> list = new ArrayList<>();
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
			if (m.isAlive() && m.alignment == Char.Alignment.ENEMY && Dungeon.level.heroFOV[m.pos]
					&& Dungeon.level.distance( hero.pos, m.pos ) <= REACH) list.add( m );
		}
		return list;
	}

	private static float power( Hero hero ){
		return 1f + 0.1f * hero.pointsInTalent( Talent.HIGH_STAKES );
	}

	public static int min( Rank r, Hero hero ){ return Math.round( r.min * power( hero ) ); }
	public static int max( Rank r, Hero hero ){ return Math.round( r.max * power( hero ) ); }

	@Override
	protected void activate( ClassArmor armor, Hero hero, Integer target ) {
		if (targets( hero ).isEmpty()){
			GLog.w( Messages.get( this, "no_target" ) );
			return;
		}
		GameScene.show( new WndShowdown( this, armor, hero ) );
	}

	//패를 받는 순간 충전을 씀 (받아 본 뒤에는 물릴 수 없음)
	public void ante( ClassArmor armor, Hero hero ){
		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();
	}

	//패를 냄: 적마다 카드가 날아가 꽂힘
	public void play( final ClassArmor armor, final Hero hero, final Hand hand ){
		Invisibility.dispel();
		final ArrayList<Mob> foes = targets( hero );
		hero.busy();
		hero.sprite.showStatus( CharSprite.POSITIVE, hand.rank.title() );
		if (foes.isEmpty()){
			hero.spendAndNext( Actor.TICK );
			return;
		}
		hero.sprite.zap( foes.get( 0 ).pos );
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 1.4f );
		final int[] left = { foes.size() }, dealt = { 0 }, slain = { 0 };
		final TrumpDeck deck = new TrumpDeck();
		for (final Mob m : foes){
			((MissileSprite) hero.sprite.parent.recycle( MissileSprite.class )).reset( hero.sprite, m.sprite, deck.new TrumpCard(), new Callback() {
				@Override
				public void call() {
					if (m.isAlive()) strike( hero, m, hand, dealt );
					if (!m.isAlive()) slain[0]++;
					if (--left[0] == 0) finish( armor, hero, hand, foes.size(), dealt[0], slain[0] );
				}
			} );
		}
	}

	private void strike( Hero hero, Mob m, Hand hand, int[] dealt ){
		int before = m.HP;
		m.damage( Hero.heroDamageIntRange( min( hand.rank, hero ), max( hand.rank, hero ) ), this );
		dealt[0] += Math.max( 0, before - Math.max( 0, m.HP ) );
		if (m.sprite != null) m.sprite.centerEmitter().burst( Speck.factory( Speck.LIGHT ), 4 );
		Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 1.3f );
		if (!m.isAlive()) return;
		if (hand.key.suit == SPADE)     Buff.affect( m, Bleeding.class ).set( min( hand.rank, hero ) * 0.4f );
		else if (hand.key.suit == CLUB) Buff.prolong( m, Roots.class, 3f );
	}

	private void finish( ClassArmor armor, Hero hero, Hand hand, int foes, int dealt, int slain ){
		if (hand.key.suit == HEART && hero.isAlive()){
			int heal = Math.min( hero.HT - hero.HP, Math.max( 1, Math.min( hero.HT / 5, Math.round( dealt * 0.15f ) ) ) );
			if (heal > 0){
				hero.HP += heal;
				hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
			}
		} else if (hand.key.suit == DIAMOND){
			int gold = GamblerTalents.goldBonus( foes * (10 + 2 * Dungeon.scalingDepth()) );
			Dungeon.gold += gold;
			Statistics.goldCollected += gold;
			hero.sprite.showStatusWithIcon( CharSprite.NEUTRAL, Integer.toString( gold ), FloatingText.GOLD );
			Sample.INSTANCE.play( Assets.Sounds.GOLD );
		}
		int rake = hero.pointsInTalent( Talent.RAKE_IN );
		if (rake > 0 && slain > 0){
			armor.charge = Math.min( 100, armor.charge + 4 * rake * slain );
			armor.updateQuickslot();
		}
		hero.spendAndNext( Actor.TICK );
	}

	@Override
	public int icon() {
		return HeroIcon.SHOWDOWN;
	}

	@Override
	public Talent[] talents() {
		return new Talent[]{ Talent.BOTTOM_DEAL, Talent.HIGH_STAKES, Talent.RAKE_IN, Talent.HEROIC_ENERGY };
	}
}
