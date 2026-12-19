/*
 * Shattered Pixel Dungeon 모드: 하이 롤러(도박사 두 번째 전직)의 룰렛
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
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.DealersRake;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.HouseOfFortune;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndRoulette;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.Image;
import com.watabou.noosa.Visual;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

import java.util.ArrayList;

//도박사 갑옷 기술 '운명의 룰렛'의 칸·버프 (판을 돌려 무작위 칸의 전투 버프를 받음, 나쁜 칸 없음)
// 예전(12-19 낮)에는 하이 롤러 전직의 룰렛 횟수 버프였음 — 예전 저장에 붙어 있으면 스스로 떨어짐
public class RouletteSpins extends Buff {

	{
		type = buffType.POSITIVE;
		revivePersists = true;
	}

	public static final float BOON_TURNS = 20f;

	//룰렛 칸: 위쪽 0도에서 시계 방향 (tools/art-src/roulette/roulette.py 와 같은 차례·너비)
	public enum Sector {
		POWER   ( 0xFF6A6A ),
		SWIFT   ( 0x5AD8E2 ),
		GUARD   ( 0x7A9CFF ),
		FOCUS   ( 0x78DC78 ),
		DODGE   ( 0xB888F0 ),
		CRIT    ( 0xFFA850 ),
		LEECH   ( 0xFF78BC ),
		JACKPOT ( 0xFFE070 );

		public final int color;
		Sector( int color ){ this.color = color; }

		public static final float JACK_W = 18f;
		public static final float NORMAL_W = (360f - JACK_W) / 7f;

		public float width(){ return this == JACKPOT ? JACK_W : NORMAL_W; }
		public float start(){ return ordinal() * NORMAL_W; }

		public String title(){ return Messages.get( RouletteSpins.class, "s_" + name().toLowerCase() ); }
		public String effect(){ return Messages.get( RouletteSpins.class, "e_" + name().toLowerCase() ); }

		//판 위의 각도(위 0도, 시계 방향)에 있는 칸
		public static Sector at( float deg ){
			deg = ((deg % 360f) + 360f) % 360f;
			for (Sector s : values()){
				if (deg >= s.start() && deg < s.start() + s.width()) return s;
			}
			return JACKPOT;
		}
	}

	@Override
	public boolean act() {
		//예전 저장의 하이 롤러 룰렛 횟수 버프: 슬롯머신으로 바꿔 주고 떨어짐
		if (target instanceof Hero && ((Hero) target).subClass == HeroSubClass.HIGH_ROLLER
				&& target.buff( HighRollerSlots.class ) == null){
			Buff.affect( target, HighRollerSlots.class ).welcome();
		}
		detach();
		return true;
	}

	// ---- 특성 ----

	//잭팟 확률: 판 너비 그대로 5%, 기운 바퀴 한 단계마다 +4%p
	public static float jackpotChance( Hero hero ){
		return Sector.JACK_W / 360f + 0.04f * (hero == null ? 0 : hero.pointsInTalent( Talent.LOADED_WHEEL ));
	}

	//판을 돌려 멈출 칸 (잭팟이 아니면 일곱 칸 가운데 고르게)
	public static Sector roll( Hero hero ){
		if (Random.Float() < jackpotChance( hero )) return Sector.JACKPOT;
		return Sector.values()[ Random.Int( 7 ) ];
	}

	//더블 다운: 룰렛 버프 지속 시간·보호막 +25/50/75/100%
	public static float boonMult( Hero hero ){
		return 1f + 0.25f * (hero == null ? 0 : hero.pointsInTalent( Talent.DOUBLE_DOWN ));
	}

	//쓰러뜨린 적: 렛 잇 라이드(룰렛 버프 지속 +1/2/3/4턴) · 하이 롤러 현상금
	public static void onEnemySlain( Mob m ){
		Hero hero = Dungeon.hero;
		if (hero == null || !hero.isAlive() || !LuckyChips.countsForChips( m )) return;
		int ride = hero.pointsInTalent( Talent.LET_IT_RIDE );
		if (ride > 0){
			for (Boon b : hero.buffs( Boon.class )){
				b.extend( ride );
				b.total = Math.max( b.total, b.cooldown() );
			}
			if (hasBoon( hero )) BuffIndicator.refreshHero();
		}
		HighRollerSlots.onEnemySlain( m );
		com.shatteredpixel.shatteredpixeldungeon.items.platinum.PlatinumTonic.onEnemySlain( m );
	}

	//바늘이 멈춘 칸의 버프를 줌. 잭팟은 서로 다른 버프 셋. 받은 칸 목록을 돌려줌
	public static ArrayList<Sector> apply( Hero hero, Sector s ){
		ArrayList<Sector> got = new ArrayList<>();
		if (s == Sector.JACKPOT){
			ArrayList<Sector> pool = new ArrayList<>();
			for (Sector x : Sector.values()) if (x != Sector.JACKPOT) pool.add( x );
			Random.shuffle( pool );
			for (int i = 0; i < 3; i++) got.add( pool.get( i ) );
			GLog.p( Messages.get( RouletteSpins.class, "jackpot" ) );
			Sample.INSTANCE.play( Assets.Sounds.LEVELUP, 0.8f, 1.2f );
		} else {
			got.add( s );
		}

		float mult = boonMult( hero );
		for (Sector x : got){
			grant( hero, x, mult );
			GLog.p( Messages.get( RouletteSpins.class, "got", x.title(), x.effect() ) );
		}

		if (hero.sprite != null){
			hero.sprite.showStatus( got.size() > 1 ? Sector.JACKPOT.color : got.get( 0 ).color,
					got.size() > 1 ? Sector.JACKPOT.title() : got.get( 0 ).title() );
			hero.sprite.emitter().burst( Speck.factory( got.size() > 1 ? Speck.STAR : Speck.COIN ), got.size() > 1 ? 12 : 6 );
		}
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 0.9f );
		BuffIndicator.refreshHero();
		return got;
	}

	private static void grant( Hero hero, Sector s, float mult ){
		float turns = BOON_TURNS * mult;
		switch (s){
			case POWER: Buff.prolong( hero, Power.class, turns ).total = turns; break;
			case SWIFT: Buff.prolong( hero, Swift.class, turns ).total = turns; break;
			case FOCUS: Buff.prolong( hero, Focus.class, turns ).total = turns; break;
			case DODGE: Buff.prolong( hero, Dodge.class, turns ).total = turns; break;
			case CRIT:  Buff.prolong( hero, Crit.class, turns ).total = turns; break;
			case LEECH: Buff.prolong( hero, Leech.class, turns ).total = turns; break;
			case GUARD:
				int amt = Math.round( hero.HT * 0.25f * mult );
				Buff.affect( hero, Barrier.class ).setShield( amt );
				break;
			default: break;
		}
	}

	// ---- 룰렛 버프 효과 ----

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
				enemy.sprite.showStatus( Sector.CRIT.color, Messages.get( RouletteSpins.class, "crit" ) );
			}
		}
		if (hero.buff( Leech.class ) != null && enemy != null){
			int heal = Math.round( Math.min( dmg, enemy.HP ) * 0.2f );
			if (heal > 0 && hero.HP < hero.HT){
				heal = Math.min( heal, hero.HT - hero.HP );
				hero.HP += heal;
				if (hero.sprite != null){
					hero.sprite.showStatusWithIcon( com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite.POSITIVE,
							Integer.toString( heal ), com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText.HEALING );
				}
			}
		}
		return dmg;
	}

	//룰렛 칸 버프 (지속 시간이 지나면 사라짐)
	public static abstract class Boon extends FlavourBuff {
		{ type = buffType.POSITIVE; announced = true; }
		public float total = BOON_TURNS;
		public void extend( float turns ){ spend( turns ); }
		protected abstract Sector sector();
		protected abstract int iconIndex();

		@Override
		public int icon() { return iconIndex(); }
		@Override
		public void tintIcon( Image icon ) {
			int c = sector().color;
			icon.hardlight( ((c >> 16) & 0xFF) / 255f, ((c >> 8) & 0xFF) / 255f, (c & 0xFF) / 255f );
		}
		@Override
		public float iconFadePercent() { return Math.max( 0, (total - visualcooldown()) / total ); }
		@Override
		public String name() { return Messages.get( RouletteSpins.class, "s_" + sector().name().toLowerCase() ); }
		@Override
		public String desc() {
			return Messages.get( RouletteSpins.class, "boon_desc", sector().effect(), dispTurns() );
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
		protected Sector sector(){ return Sector.POWER; }
		protected int iconIndex(){ return BuffIndicator.WEAPON; }
	}
	public static class Swift extends Boon {
		protected Sector sector(){ return Sector.SWIFT; }
		protected int iconIndex(){ return BuffIndicator.HASTE; }
	}
	public static class Focus extends Boon {
		protected Sector sector(){ return Sector.FOCUS; }
		protected int iconIndex(){ return BuffIndicator.MARK; }
	}
	public static class Dodge extends Boon {
		protected Sector sector(){ return Sector.DODGE; }
		protected int iconIndex(){ return BuffIndicator.SHADOWS; }
	}
	public static class Crit extends Boon {
		protected Sector sector(){ return Sector.CRIT; }
		protected int iconIndex(){ return BuffIndicator.BLESS; }
	}
	public static class Leech extends Boon {
		protected Sector sector(){ return Sector.LEECH; }
		protected int iconIndex(){ return BuffIndicator.HEART; }
	}

}
