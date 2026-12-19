/*
 * Shattered Pixel Dungeon 모드: 도박사 기본 특성 (1~3티어)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GamblerDeck;
import com.shatteredpixel.shatteredpixeldungeon.items.rings.Ring;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//도박사 기본 특성의 효과를 한곳에 모음
// T1 운수 좋은 식사 · 꾼의 눈썰미 · 첫 패 · 허세
// T2 축배 · 판돈 올리기 · 손기술 · 하우스 엣지 · 예비 카드
// T3 올인 · 연승
public class GamblerTalents {

	private static GamblerDeck deck( Hero hero ){
		return hero == null ? null : hero.belongings.getItem( GamblerDeck.class );
	}

	// ── T1 운수 좋은 식사: 먹으면 체력 3/5 또는 카드덱 1/2장 (반반) ──
	public static void onFoodEaten( Hero hero ){
		int pts = hero.pointsInTalent( Talent.LUCKY_MEAL );
		if (pts <= 0) return;
		GamblerDeck d = deck( hero );
		boolean canCharge = d != null && d.charges() < d.maxCharges();
		if (canCharge && Random.Int( 2 ) == 0){
			d.addCharges( pts );
			hero.sprite.showStatus( 0xFF66CC, Messages.get( GamblerTalents.class, "meal_card", pts ) );
		} else {
			int heal = Math.min( hero.HT - hero.HP, 1 + 2 * pts );
			if (heal > 0){
				hero.HP += heal;
				hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
			}
		}
	}

	// ── T1 꾼의 눈썰미: 무기·갑옷(+2는 반지도)을 주우면 저주 여부를 앎 ──
	public static void onItemCollected( Hero hero, Item item ){
		int pts = hero.pointsInTalent( Talent.GAMBLERS_EYE );
		if (pts <= 0 || item == null) return;
		if (item instanceof Weapon || item instanceof Armor || (pts >= 2 && item instanceof Ring)){
			item.cursedKnown = true;
		}
	}

	// ── T1 첫 패: 처음 맞히는 적에게 던진 트럼프 카드는 페어로 침 (1.5배, +2는 2배) ──
	public static class OpeningMark extends Buff {
		{ revivePersists = true; }
	}

	//트럼프 카드가 맞았을 때 (TrumpDeck.proc). pair: 이미 페어였는지
	public static int onTrumpHit( Char attacker, Char defender, int damage, boolean pair ){
		if (!(attacker instanceof Hero)) return damage;
		Hero hero = (Hero) attacker;
		int pts = hero.pointsInTalent( Talent.OPENING_HAND );
		if (pts > 0 && defender.buff( OpeningMark.class ) == null){
			Buff.affect( defender, OpeningMark.class );
			float want = pts >= 2 ? 2f : 1.5f;
			float have = pair ? 1.5f : 1f;
			if (want > have){
				damage = Math.round( damage * want / have );
				if (defender.sprite != null && defender.sprite.visible){
					defender.sprite.showStatus( 0xFFDD55, Messages.get( GamblerTalents.class, "opening" ) );
				}
			}
		}
		return damage;
	}

	// ── T1 허세: 피하면 다음 공격 피해 +2/+4 ──
	public static class BluffBonus extends Buff {
		{ type = buffType.POSITIVE; announced = false; }
		public int bonus = 0;

		@Override
		public int icon() { return BuffIndicator.MOMENTUM; }
		@Override
		public void tintIcon( Image icon ) { icon.hardlight( 1f, 0.85f, 0.35f ); }
		@Override
		public String iconTextDisplay() { return "+" + bonus; }
		@Override
		public String name() { return Messages.get( this, "name" ); }
		@Override
		public String desc() { return Messages.get( this, "desc", bonus ); }

		@Override
		public void storeInBundle( Bundle bundle ) { super.storeInBundle( bundle ); bundle.put( "bonus", bonus ); }
		@Override
		public void restoreFromBundle( Bundle bundle ) { super.restoreFromBundle( bundle ); bonus = bundle.getInt( "bonus" ); }
	}

	public static void onHeroDodged( Hero hero ){
		int pts = hero.pointsInTalent( Talent.GAMBLER_BLUFF );
		if (pts <= 0) return;
		BluffBonus b = Buff.affect( hero, BluffBonus.class );
		b.bonus = 2 * pts;
	}

	// ── T2 축배: 음식을 먹으면 다음 아르카나 카드 효과 1.25/1.5배 ──
	public static class Toast extends Buff {
		{ type = buffType.POSITIVE; announced = false; }
		public float mult = 1f;

		@Override
		public int icon() { return BuffIndicator.SPELL_FOOD; }
		@Override
		public void tintIcon( Image icon ) { icon.hardlight( 1f, 0.5f, 0.8f ); }
		@Override
		public String name() { return Messages.get( this, "name" ); }
		@Override
		public String desc() { return Messages.get( this, "desc", Math.round( (mult - 1f) * 100 ) ); }

		@Override
		public void storeInBundle( Bundle bundle ) { super.storeInBundle( bundle ); bundle.put( "mult", mult ); }
		@Override
		public void restoreFromBundle( Bundle bundle ) { super.restoreFromBundle( bundle ); mult = bundle.getFloat( "mult" ); }
	}

	public static void onFoodEatenToast( Hero hero ){
		int pts = hero.pointsInTalent( Talent.TOAST );
		if (pts <= 0) return;
		Buff.affect( hero, Toast.class ).mult = 1f + 0.25f * pts;
	}

	//카드덱을 한 장 쓸 때: 축배(쓰면 사라짐) · 올인(마지막 한 장) 배율
	public static float cardEffectMult( Hero hero, boolean lastCard ){
		float m = 1f;
		Toast t = hero.buff( Toast.class );
		if (t != null){
			m *= t.mult;
			t.detach();
		}
		int allIn = hero.pointsInTalent( Talent.ALL_IN );
		if (lastCard && allIn > 0){
			m *= 1f + 0.2f * allIn;
			hero.sprite.showStatus( 0xFFD45A, Messages.get( GamblerTalents.class, "all_in" ) );
		}
		return m;
	}

	// ── T2 판돈 올리기: 주문서·물약을 쓰면 다음 트럼프 카드 숫자 +3/+5 ──
	public static class Stakes extends Buff {
		{ type = buffType.POSITIVE; announced = false; }
		public int bonus = 0;

		@Override
		public int icon() { return BuffIndicator.THROWN_WEP; }
		@Override
		public void tintIcon( Image icon ) { icon.hardlight( 1f, 0.8f, 0.3f ); }
		@Override
		public String iconTextDisplay() { return "+" + bonus; }
		@Override
		public String name() { return Messages.get( this, "name" ); }
		@Override
		public String desc() { return Messages.get( this, "desc", bonus ); }

		@Override
		public void storeInBundle( Bundle bundle ) { super.storeInBundle( bundle ); bundle.put( "bonus", bonus ); }
		@Override
		public void restoreFromBundle( Bundle bundle ) { super.restoreFromBundle( bundle ); bonus = bundle.getInt( "bonus" ); }
	}

	public static void onConsumableUsed( Hero hero ){
		int pts = hero.pointsInTalent( Talent.RAISE_STAKES );
		if (pts <= 0) return;
		Buff.affect( hero, Stakes.class ).bonus = 1 + 2 * pts;
	}

	//트럼프 카드 숫자에 더할 값 (쓰면 사라짐)
	public static int takeStakes( Char owner ){
		if (!(owner instanceof Hero)) return 0;
		Stakes s = owner.buff( Stakes.class );
		if (s == null) return 0;
		int b = s.bonus;
		s.detach();
		return b;
	}

	// ── T2 손기술: A가 11이 될 확률 50% → 75%/100% ──
	public static float aceHighChance( Char owner ){
		if (!(owner instanceof Hero)) return 0.5f;
		int pts = ((Hero) owner).pointsInTalent( Talent.SLEIGHT_OF_HAND );
		return pts >= 2 ? 1f : (pts == 1 ? 0.75f : 0.5f);
	}

	// ── T2 하우스 엣지: 금화 +10/20%, 상점 가격 -10/20% ──
	public static int goldBonus( int quantity ){
		Hero hero = Dungeon.hero;
		if (hero == null) return quantity;
		int pts = hero.pointsInTalent( Talent.HOUSE_EDGE );
		//모드: 하이 롤러 황금 손 (+15/30/45%)
		int gt = hero.pointsInTalent( Talent.GOLDEN_TOUCH );
		if (pts <= 0 && gt <= 0) return quantity;
		return Math.round( quantity * (1f + 0.1f * pts + 0.15f * gt) );
	}

	public static int shopPrice( int price ){
		Hero hero = Dungeon.hero;
		if (hero == null) return price;
		int pts = hero.pointsInTalent( Talent.HOUSE_EDGE );
		if (pts <= 0) return price;
		return Math.max( 1, Math.round( price * (1f - 0.1f * pts) ) );
	}

	// ── T2 예비 카드: 새 층에 처음 내려가면 카드덱 1/2장 ──
	public static void onNewFloor( Hero hero ){
		if (hero == null) return;
		int pts = hero.pointsInTalent( Talent.SPARE_CARDS );
		GamblerDeck d = deck( hero );
		if (pts <= 0 || d == null) return;
		d.addCharges( pts );
		GLog.p( Messages.get( GamblerTalents.class, "spare_cards", pts ) );
	}

	// ── T3 연승: 쓰러뜨릴 때마다 +1 (최대 2/4/6), 하나당 모든 공격 피해 +4%, 피해를 받으면 절반 ──
	public static class WinningStreak extends Buff {
		{ type = buffType.POSITIVE; announced = false; revivePersists = true; }
		public int stacks = 0;

		@Override
		public int icon() { return stacks > 0 ? BuffIndicator.COMBO : BuffIndicator.NONE; }
		@Override
		public void tintIcon( Image icon ) { icon.hardlight( 1f, 0.82f, 0.3f ); }
		@Override
		public String iconTextDisplay() { return Integer.toString( stacks ); }
		@Override
		public String name() { return Messages.get( this, "name" ); }
		@Override
		public String desc() { return Messages.get( this, "desc", stacks, stacks * 4 ); }

		@Override
		public void storeInBundle( Bundle bundle ) { super.storeInBundle( bundle ); bundle.put( "stacks", stacks ); }
		@Override
		public void restoreFromBundle( Bundle bundle ) { super.restoreFromBundle( bundle ); stacks = bundle.getInt( "stacks" ); }
	}

	public static void onEnemySlain( Mob m ){
		Hero hero = Dungeon.hero;
		if (hero == null || !hero.isAlive()) return;
		int pts = hero.pointsInTalent( Talent.WINNING_STREAK );
		if (pts <= 0) return;
		WinningStreak w = Buff.affect( hero, WinningStreak.class );
		int cap = 2 * pts;
		if (w.stacks < cap){
			w.stacks++;
			BuffIndicator.refreshHero();
			if (hero.sprite != null) hero.sprite.showStatus( 0xFFD45A, Messages.get( GamblerTalents.class, "streak", w.stacks ) );
		}
	}

	public static void onHeroDamaged( Hero hero ){
		WinningStreak w = hero.buff( WinningStreak.class );
		if (w == null || w.stacks <= 0) return;
		w.stacks /= 2;
		BuffIndicator.refreshHero();
	}

	public static float streakMult( Char ch ){
		if (!(ch instanceof Hero)) return 1f;
		WinningStreak w = ch.buff( WinningStreak.class );
		if (w == null || w.stacks <= 0) return 1f;
		return 1f + 0.04f * w.stacks;
	}

	//영웅 공격(근접·투척·트럼프)에 허세·연승을 얹음 (Talent.onAttackProc에서 부름)
	public static int onAttackProc( Hero hero, int dmg ){
		BluffBonus b = hero.buff( BluffBonus.class );
		if (b != null){
			dmg += b.bonus;
			b.detach();
		}
		return Math.round( dmg * streakMult( hero ) );
	}
}
