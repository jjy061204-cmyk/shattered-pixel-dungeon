/*
 * Shattered Pixel Dungeon 모드: 도박사 갑옷 기술 '운명의 동전'의 확률·버프·손해
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

import java.util.ArrayList;

//앞면(태양) = 공격 버프, 뒷면(달) = 수비 버프. 맞히면 고른 면의 버프 가운데 서로 다른 둘, 틀리면 체력과 금화를 잃음
//(예전 12-19~24의 룰렛 RouletteSpins 자리. 버프 일곱 가지는 그때 것 그대로이고 예전 저장의 버프도 이리로 옴)
public class CoinFlip extends Buff {

	{
		type = buffType.POSITIVE;
		revivePersists = true;
	}

	public static final float BOON_TURNS = 20f;
	public static final int WIN_BOONS = 2;
	public static final float HP_LOSS = 0.15f;     //최대 체력 비율 (이걸로 쓰러지지는 않음)
	public static final float GOLD_LOSS = 0.10f;   //가진 금화 비율

	public enum Face {
		HEADS( 0xFFD860 ), TAILS( 0xBCCBF4 );
		public final int color;
		Face( int color ){ this.color = color; }
		public Face other(){ return this == HEADS ? TAILS : HEADS; }
		public String title(){ return Messages.get( CoinFlip.class, name().toLowerCase( java.util.Locale.ENGLISH ) ); }
	}

	public enum Kind {
		POWER( Face.HEADS, 0xFF6A6A ), SWIFT( Face.HEADS, 0x5AD8E2 ), FOCUS( Face.HEADS, 0x78DC78 ), CRIT( Face.HEADS, 0xFFA850 ),
		GUARD( Face.TAILS, 0x7A9CFF ), DODGE( Face.TAILS, 0xB888F0 ), LEECH( Face.TAILS, 0xFF78BC );
		public final Face face;
		public final int color;
		Kind( Face face, int color ){ this.face = face; this.color = color; }
		public String title(){ return Messages.get( CoinFlip.class, "s_" + name().toLowerCase( java.util.Locale.ENGLISH ) ); }
		public String effect(){ return Messages.get( CoinFlip.class, "e_" + name().toLowerCase( java.util.Locale.ENGLISH ) ); }
	}

	@Override
	public boolean act() {
		//아주 예전 저장의 하이 롤러 룰렛 횟수 버프: 슬롯머신으로 바꿔 주고 떨어짐
		if (target instanceof Hero && ((Hero) target).subClass == HeroSubClass.HIGH_ROLLER
				&& target.buff( HighRollerSlots.class ) == null){
			Buff.affect( target, HighRollerSlots.class ).welcome();
		}
		detach();
		return true;
	}

	// ---- 던지기 ----

	//기울어진 동전: 고른 면이 나올 확률 50 → 55/60/65/70%
	public static float chance( Hero hero ){
		return 0.5f + 0.05f * (hero == null ? 0 : hero.pointsInTalent( Talent.LOADED_COIN ));
	}

	public static Face toss( Hero hero, Face guess ){
		return Random.Float() < chance( hero ) ? guess : guess.other();
	}

	//맞힘: 고른 면의 버프 가운데 서로 다른 둘. 더블 다운: 25/50/75/100% 확률로 남은 버프 가운데 하나 더 (어느 면이든)
	public static ArrayList<String> win( Hero hero, Face guess ){
		ArrayList<Kind> side = new ArrayList<>(), rest = new ArrayList<>(), got = new ArrayList<>();
		for (Kind k : Kind.values()) (k.face == guess ? side : rest).add( k );
		Random.shuffle( side );
		while (got.size() < WIN_BOONS) got.add( side.remove( 0 ) );
		rest.addAll( side );
		if (Random.Float() < 0.25f * hero.pointsInTalent( Talent.DOUBLE_DOWN )) got.add( Random.element( rest ) );

		ArrayList<String> lines = new ArrayList<>();
		for (Kind k : got){
			give( hero, k );
			lines.add( "_" + k.title() + "_ " + k.effect() );
			GLog.p( Messages.get( CoinFlip.class, "got", k.title(), k.effect() ) );
		}
		hero.sprite.showStatus( guess.color, Messages.get( CoinFlip.class, "hit" ) );
		hero.sprite.emitter().burst( Speck.factory( Speck.STAR ), 8 );
		Sample.INSTANCE.play( Assets.Sounds.LEVELUP, 0.7f, 1.2f );
		BuffIndicator.refreshHero();
		return lines;
	}

	private static void give( Hero hero, Kind k ){
		switch (k){
			case POWER: Buff.prolong( hero, Power.class, BOON_TURNS ).fresh(); break;
			case SWIFT: Buff.prolong( hero, Swift.class, BOON_TURNS ).fresh(); break;
			case FOCUS: Buff.prolong( hero, Focus.class, BOON_TURNS ).fresh(); break;
			case CRIT:  Buff.prolong( hero, Crit.class, BOON_TURNS ).fresh(); break;
			case DODGE: Buff.prolong( hero, Dodge.class, BOON_TURNS ).fresh(); break;
			case LEECH: Buff.prolong( hero, Leech.class, BOON_TURNS ).fresh(); break;
			case GUARD: Buff.affect( hero, Barrier.class ).setShield( Math.round( hero.HT * 0.25f ) ); break;
		}
	}

	//틀렸을 때 잃을 체력: 최대 체력의 15%, 적어도 1은 남음
	public static int hpLoss( Hero hero ){
		return Math.max( 0, Math.min( hero.HP - 1, Math.round( hero.HT * HP_LOSS ) ) );
	}

	//틀렸을 때 잃을 금화: 가진 금화의 10% (올림)
	public static int goldLoss(){
		return (int) Math.ceil( Dungeon.gold * GOLD_LOSS );
	}

	public static ArrayList<String> lose( Hero hero ){
		int hp = hpLoss( hero ), gold = goldLoss();
		hero.HP -= hp;
		Dungeon.gold -= gold;
		if (hp > 0) hero.sprite.showStatusWithIcon( CharSprite.NEGATIVE, Integer.toString( hp ), FloatingText.PHYS_DMG );
		if (gold > 0) hero.sprite.showStatusWithIcon( CharSprite.NEGATIVE, "-" + gold, FloatingText.GOLD );
		hero.sprite.flash();
		Sample.INSTANCE.play( Assets.Sounds.CURSED, 0.8f );
		GLog.n( Messages.get( CoinFlip.class, "lost", hp, gold ) );
		ArrayList<String> lines = new ArrayList<>();
		lines.add( Messages.get( CoinFlip.class, "lost_hp", hp ) );
		lines.add( Messages.get( CoinFlip.class, "lost_gold", gold ) );
		return lines;
	}

	//쓰러뜨린 적: 렛 잇 라이드(동전 버프 지속 +1/2/3/4턴) · 하이 롤러 현상금
	public static void onEnemySlain( Mob m ){
		Hero hero = Dungeon.hero;
		if (hero == null || !hero.isAlive() || !LuckyChips.countsForChips( m )) return;
		int ride = hero.pointsInTalent( Talent.LET_IT_RIDE );
		if (ride > 0 && hasBoon( hero )){
			for (Boon b : hero.buffs( Boon.class )){
				b.extend( ride );
				b.total = Math.max( b.total, b.cooldown() );
			}
			BuffIndicator.refreshHero();
		}
		HighRollerSlots.onEnemySlain( m );
		com.shatteredpixel.shatteredpixeldungeon.items.platinum.PlatinumTonic.onEnemySlain( m );
	}

	// ---- 동전 버프 효과 ----

	public static boolean hasBoon( Char ch ){
		return !ch.buffs( Boon.class ).isEmpty();
	}

	public static float accuracyMult( Char ch ){
		return ch.buff( Focus.class ) != null ? 1.5f : 1f;
	}

	public static float evasionMult( Char ch ){
		return ch.buff( Dodge.class ) != null ? 1.5f : 1f;
	}

	public static float attackSpeed( Char ch ){
		return ch.buff( Swift.class ) != null ? 1.5f : 1f;
	}

	//영웅 공격(근접·투척·트럼프)에 맹공·급소·흡혈을 얹음 (Talent.onAttackProc에서 부름)
	public static int onAttackProc( Hero hero, Char enemy, int dmg ){
		if (dmg <= 0) return dmg;
		if (hero.buff( Power.class ) != null) dmg = Math.round( dmg * 1.3f );
		if (hero.buff( Crit.class ) != null && Random.Int( 4 ) == 0){
			dmg *= 2;
			if (enemy != null && enemy.sprite != null){
				enemy.sprite.showStatus( Kind.CRIT.color, Messages.get( CoinFlip.class, "crit" ) );
			}
		}
		if (hero.buff( Leech.class ) != null && enemy != null){
			int heal = Math.round( Math.min( dmg, enemy.HP ) * 0.2f );
			if (heal > 0 && hero.HP < hero.HT){
				heal = Math.min( heal, hero.HT - hero.HP );
				hero.HP += heal;
				if (hero.sprite != null){
					hero.sprite.showStatusWithIcon( CharSprite.POSITIVE,
							Integer.toString( heal ), FloatingText.HEALING );
				}
			}
		}
		return dmg;
	}

	//동전 버프 (지속 시간이 지나면 사라짐)
	public static abstract class Boon extends FlavourBuff {
		{ type = buffType.POSITIVE; announced = true; }
		public float total = BOON_TURNS;
		public void extend( float turns ){ spend( turns ); }
		//새로 받음: 아이콘이 남은 턴에 맞춰 가득 찬 데서 시작
		public void fresh(){ total = Math.max( BOON_TURNS, cooldown() ); }
		protected abstract Kind kind();
		protected abstract int iconIndex();

		@Override
		public int icon() { return iconIndex(); }
		@Override
		public void tintIcon( Image icon ) {
			int c = kind().color;
			icon.hardlight( ((c >> 16) & 0xFF) / 255f, ((c >> 8) & 0xFF) / 255f, (c & 0xFF) / 255f );
		}
		@Override
		public float iconFadePercent() { return Math.max( 0, (total - visualcooldown()) / total ); }
		@Override
		public String name() { return Messages.get( CoinFlip.class, "s_" + kind().name().toLowerCase( java.util.Locale.ENGLISH ) ); }
		@Override
		public String desc() {
			return Messages.get( CoinFlip.class, "boon_desc", kind().effect(), dispTurns() );
		}
		@Override
		public void storeInBundle( Bundle bundle ) { super.storeInBundle( bundle ); bundle.put( "total", total ); }
		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			if (bundle.contains( "total" )) total = Math.max( 1, bundle.getFloat( "total" ) );
		}
	}

	public static class Power extends Boon {
		protected Kind kind(){ return Kind.POWER; }
		protected int iconIndex(){ return BuffIndicator.WEAPON; }
	}
	public static class Swift extends Boon {
		protected Kind kind(){ return Kind.SWIFT; }
		protected int iconIndex(){ return BuffIndicator.HASTE; }
	}
	public static class Focus extends Boon {
		protected Kind kind(){ return Kind.FOCUS; }
		protected int iconIndex(){ return BuffIndicator.MARK; }
	}
	public static class Dodge extends Boon {
		protected Kind kind(){ return Kind.DODGE; }
		protected int iconIndex(){ return BuffIndicator.SHADOWS; }
	}
	public static class Crit extends Boon {
		protected Kind kind(){ return Kind.CRIT; }
		protected int iconIndex(){ return BuffIndicator.BLESS; }
	}
	public static class Leech extends Boon {
		protected Kind kind(){ return Kind.LEECH; }
		protected int iconIndex(){ return BuffIndicator.HEART; }
	}

	//예전 저장(RouletteSpins$이름)을 이어 읽을 때 씀 (ShatteredPixelDungeon)
	public static final Class<?>[] BOONS = { Power.class, Swift.class, Focus.class, Dodge.class, Crit.class, Leech.class };

}
