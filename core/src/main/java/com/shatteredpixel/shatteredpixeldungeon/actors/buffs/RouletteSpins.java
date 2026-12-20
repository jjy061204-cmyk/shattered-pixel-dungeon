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
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.BlastParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Gold;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTeleportation;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.CursedWand;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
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

//도박사 갑옷 기술 '운명의 룰렛'의 칸과 효과 (12-20 밤 개편)
// 칸: 금화 · 행운 버프 · 혼돈 · 연금술 에너지 · 속임수 · 칩 · 기적 + 좁은 잭팟
//  - 금화·에너지·칩(전직에 따라 행운 칩/플래티넘 칩, 전직 전엔 금화)은 판이 멈추면 곧바로
//  - 혼돈(저주받은 마법 막대의 이로운 쪽 효과)·속임수(카지노 속임수 일곱 가지)·기적(마법 막대의 드문 효과)은 창을 닫는 순간 터짐
//  - 행운 버프는 예전 일곱 버프 가운데 하나 (맹공·질풍·철벽·정조준·그림자 걸음·급소·흡혈)
// 예전(12-19 낮)에는 하이 롤러 전직의 룰렛 횟수 버프였음 — 예전 저장에 붙어 있으면 스스로 떨어짐
public class RouletteSpins extends Buff {

	{
		type = buffType.POSITIVE;
		revivePersists = true;
	}

	public static final float BOON_TURNS = 20f;

	//룰렛 칸: 위쪽 0도에서 시계 방향 (tools/art-src/roulette/roulette_px.py 와 같은 차례·너비)
	public enum Sector {
		GOLD    ( 0xFFA850 ),
		BOON    ( 0xFF6A6A ),
		CHAOS   ( 0xB888F0 ),
		ENERGY  ( 0x5AD8E2 ),
		TRICK   ( 0x78DC78 ),
		CHIPS   ( 0x7A9CFF ),
		MIRACLE ( 0xFF78BC ),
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

	//행운 버프 일곱 가지 (예전 룰렛 칸)
	public enum Kind {
		POWER( 0xFF6A6A ), SWIFT( 0x5AD8E2 ), GUARD( 0x7A9CFF ), FOCUS( 0x78DC78 ),
		DODGE( 0xB888F0 ), CRIT( 0xFFA850 ), LEECH( 0xFF78BC );
		public final int color;
		Kind( int color ){ this.color = color; }
		public String title(){ return Messages.get( RouletteSpins.class, "s_" + name().toLowerCase() ); }
		public String effect(){ return Messages.get( RouletteSpins.class, "e_" + name().toLowerCase() ); }
	}

	//카지노 속임수 일곱 가지
	public enum Trick { COIN_RAIN, CARD_STORM, HOUSE_RULE, GILD, DICE_HEX, SHUFFLE, FIREWORKS }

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

	//더블 다운: 룰렛 보상(금화·에너지·칩·버프 지속·보호막·속임수 피해) +25/50/75/100%
	public static float boonMult( Hero hero ){
		return 1f + 0.25f * (hero == null ? 0 : hero.pointsInTalent( Talent.DOUBLE_DOWN ));
	}

	//렛 잇 라이드: 혼돈·속임수·기적이 한 번 더 터질 확률 10/20/30/40%
	public static float encoreChance( Hero hero ){
		return 0.1f * (hero == null ? 0 : hero.pointsInTalent( Talent.LET_IT_RIDE ));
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

	// ---- 판이 멈췄을 때 ----

	//창을 닫을 때 터뜨릴 혼돈·속임수·기적 (창이 떠 있는 동안은 미뤄 둠)
	private static final ArrayList<Runnable> pending = new ArrayList<>();

	//바늘이 멈춘 칸의 보상을 줌. 창에 보여 줄 줄 목록('_이름_ 내용')을 돌려줌
	public static ArrayList<String> apply( Hero hero, Sector s ){
		ArrayList<String> lines = new ArrayList<>();
		pending.clear();
		float mult = boonMult( hero );
		if (s == Sector.JACKPOT){
			GLog.p( Messages.get( RouletteSpins.class, "jackpot" ) );
			Sample.INSTANCE.play( Assets.Sounds.LEVELUP, 0.8f, 1.2f );
			lines.add( gold( hero, mult * 1.5f ) );
			lines.add( energy( hero, mult * 1.5f ) );
			lines.add( chips( hero, mult * 1.5f ) );
			lines.add( boon( hero, mult ) );
			lines.add( Random.Int( 3 ) == 0 ? miracle( hero ) : (Random.Int( 2 ) == 0 ? chaos( hero ) : trick( hero, mult )) );
		} else {
			switch (s){
				case GOLD:    lines.add( gold( hero, mult ) ); break;
				case BOON:    lines.add( boon( hero, mult ) ); break;
				case CHAOS:   lines.add( chaos( hero ) ); break;
				case ENERGY:  lines.add( energy( hero, mult ) ); break;
				case TRICK:   lines.add( trick( hero, mult ) ); break;
				case CHIPS:   lines.add( chips( hero, mult ) ); break;
				case MIRACLE: lines.add( miracle( hero ) ); break;
				default: break;
			}
		}
		if (hero.sprite != null){
			hero.sprite.showStatus( s.color, s.title() );
			hero.sprite.emitter().burst( Speck.factory( s == Sector.JACKPOT ? Speck.STAR : Speck.COIN ), s == Sector.JACKPOT ? 12 : 6 );
		}
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 0.9f );
		BuffIndicator.refreshHero();
		return lines;
	}

	//창이 닫힌 뒤 미뤄 둔 효과를 터뜨림 (WndRoulette.hide)
	public static void firePending(){
		ArrayList<Runnable> run = new ArrayList<>( pending );
		pending.clear();
		for (Runnable r : run) r.run();
	}

	private static String line( String titleKey, String text ){
		return "_" + Messages.get( RouletteSpins.class, titleKey ) + "_ " + text;
	}

	// 금화: (25 + 12×층) ±20%
	private static String gold( Hero hero, float mult ){
		int d = Math.max( 1, Dungeon.depth );
		int g = Math.round( (25 + 12 * d) * mult * Random.Float( 0.8f, 1.2f ) );
		Dungeon.gold += g;
		hero.sprite.showStatusWithIcon( CharSprite.NEUTRAL, Integer.toString( g ), FloatingText.GOLD );
		return line( "s_gold", Messages.get( RouletteSpins.class, "r_gold", g ) );
	}

	// 연금술 에너지: 3 + 층/3
	private static String energy( Hero hero, float mult ){
		int d = Math.max( 1, Dungeon.depth );
		int e = Math.max( 1, Math.round( (3 + d / 3f) * mult ) );
		Dungeon.energy += e;
		hero.sprite.showStatusWithIcon( 0x44CCFF, Integer.toString( e ), FloatingText.ENERGY );
		return line( "s_energy", Messages.get( RouletteSpins.class, "r_energy", e ) );
	}

	// 칩: 하이 롤러 = 플래티넘 칩 3 + 층/4, 뽑기를 가진 도박사(운명의 딜러·마스터) = 행운 칩 1 + 층/10, 그 밖 = 금화 조금 더
	private static String chips( Hero hero, float mult ){
		int d = Math.max( 1, Dungeon.depth );
		HighRollerSlots hs = hero.buff( HighRollerSlots.class );
		LuckyChips lc = hero.buff( LuckyChips.class );
		if (hs != null){
			int n = Math.max( 1, Math.round( (3 + d / 4f) * mult ) );
			Dungeon.platinum += n;
			hs.refreshButton();
			hero.sprite.showStatus( 0xE8F0FF, Messages.get( RouletteSpins.class, "r_platinum_status", n ) );
			return line( "s_chips", Messages.get( RouletteSpins.class, "r_platinum", n ) );
		} else if (lc != null){
			int n = Math.max( 1, Math.round( (1 + d / 10f) * mult ) );
			lc.gain( n );
			return line( "s_chips", Messages.get( RouletteSpins.class, "r_lucky", n ) );
		} else {
			int g = Math.round( (15 + 8 * d) * mult * Random.Float( 0.8f, 1.2f ) );
			Dungeon.gold += g;
			return line( "s_chips", Messages.get( RouletteSpins.class, "r_nochips", g ) );
		}
	}

	// 행운 버프: 일곱 가지 가운데 하나
	private static String boon( Hero hero, float mult ){
		Kind k = Random.element( Kind.values() );
		float turns = BOON_TURNS * mult;
		switch (k){
			case POWER: Buff.prolong( hero, Power.class, turns ).total = turns; break;
			case SWIFT: Buff.prolong( hero, Swift.class, turns ).total = turns; break;
			case FOCUS: Buff.prolong( hero, Focus.class, turns ).total = turns; break;
			case DODGE: Buff.prolong( hero, Dodge.class, turns ).total = turns; break;
			case CRIT:  Buff.prolong( hero, Crit.class, turns ).total = turns; break;
			case LEECH: Buff.prolong( hero, Leech.class, turns ).total = turns; break;
			case GUARD: Buff.affect( hero, Barrier.class ).setShield( Math.round( hero.HT * 0.25f * mult ) ); break;
		}
		GLog.p( Messages.get( RouletteSpins.class, "got", k.title(), k.effect() ) );
		return "_" + k.title() + "_ " + k.effect();
	}

	// ---- 혼돈·기적: 저주받은 마법 막대의 효과를 '이로운 쪽'으로만 (가장 가까운 보이는 적을 향해) ----

	//쓰지 않는 효과: 마법 막대가 있어야 하는 것·장난(가짜 오류 창)·특성 바꾸기 창·겉모습만 바뀌는 것,
	//그리고 터진 자리가 영웅과 가까우면 영웅도 휘말리는 폭발(2칸 안)·가스(3칸 안)
	private static boolean banned( CursedWand.CursedEffect e, Hero hero, Ballistica bolt ){
		if (e instanceof CursedWand.RandomWand || e instanceof CursedWand.AbortRetryFail
				|| e instanceof CursedWand.RandomTransmogrify || e instanceof CursedWand.HeroShapeShift) return true;
		int d = Dungeon.level.distance( hero.pos, bolt.collisionPos );
		if (e instanceof CursedWand.Explosion && d <= 2) return true;
		if (e instanceof CursedWand.RandomGas && d <= 3) return true;
		return false;
	}

	private static String chaos( Hero hero ){
		return wild( hero, false );
	}

	private static String miracle( Hero hero ){
		return wild( hero, true );
	}

	private static String wild( Hero hero, boolean rare ){
		final Ballistica bolt = aim( hero );
		CursedWand.CursedEffect e = null;
		for (int i = 0; i < 30; i++){
			if (rare) e = Random.Int( 100 ) < 85 ? CursedWand.randomValidRareEffect( null, hero, bolt, true )
					: CursedWand.randomValidVeryRareEffect( null, hero, bolt, true );
			else e = Random.Int( 3 ) < 2 ? CursedWand.randomValidCommonEffect( null, hero, bolt, true )
					: CursedWand.randomValidUncommonEffect( null, hero, bolt, true );
			if (!banned( e, hero, bolt )) break;
			e = null;
		}
		if (e == null) e = new CursedWand.LightningBolt();
		final CursedWand.CursedEffect fx = e;
		final boolean rr = rare;
		pending.add( new Runnable() {
			@Override
			public void run() {
				fireWild( hero, fx );
				if (Random.Float() < encoreChance( hero )){
					GLog.p( Messages.get( RouletteSpins.class, "encore" ) );
					wild( hero, rr );
					firePending();
				}
			}
		} );
		String name = Messages.get( RouletteSpins.class, "w_" + e.getClass().getSimpleName().toLowerCase() );
		return line( rare ? "s_miracle" : "s_chaos", name );
	}

	private static void fireWild( Hero hero, CursedWand.CursedEffect picked ){
		if (hero == null || !hero.isAlive() || hero.sprite == null) return;
		final Ballistica bolt = aim( hero );
		//창을 닫는 사이 적이 다가와 영웅이 휘말릴 자리가 되면 번개로 바꿈
		final CursedWand.CursedEffect e = banned( picked, hero, bolt ) ? new CursedWand.LightningBolt() : picked;
		e.FX( null, hero, bolt, new Callback() {
			@Override
			public void call() {
				e.effect( null, hero, bolt, true );
				GameScene.updateFog();
			}
		} );
	}

	//가장 가까운 보이는 적을 향한 마법 탄 길 (적이 없으면 보이는 아무 칸)
	private static Ballistica aim( Hero hero ){
		Char t = nearestEnemy( hero );
		int cell;
		if (t != null) cell = t.pos;
		else {
			ArrayList<Integer> cells = new ArrayList<>();
			for (int i = 0; i < Dungeon.level.length(); i++){
				if (Dungeon.level.heroFOV[i] && Dungeon.level.passable[i] && i != hero.pos
						&& Dungeon.level.distance( i, hero.pos ) >= 2 && Dungeon.level.distance( i, hero.pos ) <= 5) cells.add( i );
			}
			cell = cells.isEmpty() ? hero.pos + PathFinder.NEIGHBOURS8[Random.Int( 8 )] : Random.element( cells );
		}
		return new Ballistica( hero.pos, cell, Ballistica.MAGIC_BOLT );
	}

	private static ArrayList<Char> enemies( Hero hero, int range ){
		ArrayList<Char> out = new ArrayList<>();
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
			if (m.alignment == Char.Alignment.ENEMY && m.isAlive() && Dungeon.level.heroFOV[m.pos]
					&& Dungeon.level.distance( m.pos, hero.pos ) <= range) out.add( m );
		}
		return out;
	}

	private static Char nearestEnemy( Hero hero ){
		Char best = null;
		for (Char c : enemies( hero, 12 )){
			if (best == null || Dungeon.level.distance( c.pos, hero.pos ) < Dungeon.level.distance( best.pos, hero.pos )) best = c;
		}
		return best;
	}

	// ---- 속임수: 카지노 속임수 일곱 가지 (보이는 적이 없으면 동전만 쏟아짐) ----

	private static String trick( Hero hero, float mult ){
		final Trick t = Random.element( Trick.values() );
		final float m = mult;
		pending.add( new Runnable() {
			@Override
			public void run() {
				fireTrick( hero, t, m );
				if (Random.Float() < encoreChance( hero )){
					GLog.p( Messages.get( RouletteSpins.class, "encore" ) );
					fireTrick( hero, Random.element( Trick.values() ), m );
				}
			}
		} );
		return line( "s_trick", Messages.get( RouletteSpins.class, "t_" + t.name().toLowerCase() ) );
	}

	private static final Object TRICK_SRC = new Object();

	private static int trickDmg( float lo, float hi, float mult ){
		int d = Math.max( 1, Dungeon.scalingDepth() );
		return Math.round( Random.NormalFloat( lo + d * 0.6f, hi + d * 1.4f ) * mult );
	}

	private static void hit( Char ch, int dmg ){
		if (ch == null || !ch.isAlive()) return;
		ch.damage( dmg, TRICK_SRC );
		if (ch.sprite != null) ch.sprite.flash();
	}

	private static void fireTrick( Hero hero, Trick t, float mult ){
		if (hero == null || !hero.isAlive()) return;
		ArrayList<Char> foes = enemies( hero, 8 );
		if (foes.isEmpty()){
			//보이는 적이 없으면: 동전 비 — 둘레에 금화 몇 무더기
			int d = Math.max( 1, Dungeon.depth );
			for (int i = 0; i < 3; i++){
				int c = hero.pos + PathFinder.NEIGHBOURS8[Random.Int( 8 )];
				if (!Dungeon.level.passable[c]) c = hero.pos;
				Dungeon.level.drop( new Gold( Math.round( (4 + 3 * d) * mult ) ), c ).sprite.drop();
			}
			Sample.INSTANCE.play( Assets.Sounds.GOLD );
			GLog.i( Messages.get( RouletteSpins.class, "t_empty" ) );
			return;
		}
		GLog.p( Messages.get( RouletteSpins.class, "tf_" + t.name().toLowerCase() ) );
		switch (t){
			case COIN_RAIN:   //보이는 적 모두에게 금화 비
				Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 0.8f );
				for (Char c : foes){
					CellEmitter.get( c.pos ).burst( Speck.factory( Speck.COIN ), 8 );
					hit( c, trickDmg( 2, 4, mult ) );
				}
				break;
			case CARD_STORM:  //3칸 안 적에게 카드 칼날 + 출혈
				Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 1.5f );
				for (Char c : foes){
					if (Dungeon.level.distance( c.pos, hero.pos ) > 3) continue;
					CellEmitter.get( c.pos ).burst( Speck.factory( Speck.WOOL ), 6 );
					hit( c, trickDmg( 3, 5, mult ) );
					if (c.isAlive()) Buff.affect( c, Bleeding.class ).set( 2 + Dungeon.scalingDepth() / 3f );
				}
				break;
			case HOUSE_RULE:  //하우스 룰: 보이는 적이 6턴 동안 영웅을 공격하지 못함 (보스는 약화)
				Sample.INSTANCE.play( Assets.Sounds.CHARMS );
				for (Char c : foes){
					if (Char.hasProp( c, Char.Property.BOSS ) || Char.hasProp( c, Char.Property.MINIBOSS )){
						Buff.prolong( c, Weakness.class, 6f * mult );
					} else {
						Charm ch = Buff.affect( c, Charm.class, 6f * mult );
						ch.object = hero.id();
						c.sprite.centerEmitter().start( Speck.factory( Speck.HEART ), 0.2f, 4 );
					}
				}
				break;
			case GILD: {      //가장 가까운 적을 금으로 굳힘 (보스는 느려짐)
				Char c = nearestEnemy( hero );
				if (c == null) break;
				Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 0.6f );
				c.sprite.emitter().burst( Speck.factory( Speck.COIN ), 12 );
				if (Char.hasProp( c, Char.Property.BOSS ) || Char.hasProp( c, Char.Property.MINIBOSS )){
					Buff.prolong( c, Slow.class, 4f * mult );
				} else {
					Buff.prolong( c, Paralysis.class, 6f * mult );
				}
				break;
			}
			case DICE_HEX:    //보이는 적마다 주사위를 굴려 나쁜 상태 하나
				Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.6f, 1.8f );
				for (Char c : foes){
					float dur = 6f * mult;
					switch (Random.Int( 6 )){
						case 0: Buff.prolong( c, Slow.class, dur ); break;
						case 1: Buff.prolong( c, Weakness.class, dur ); break;
						case 2: Buff.prolong( c, Vulnerable.class, dur ); break;
						case 3: Buff.prolong( c, Blindness.class, dur ); break;
						case 4: Buff.prolong( c, Cripple.class, dur ); break;
						default: Buff.prolong( c, Vertigo.class, dur ); break;
					}
					c.sprite.emitter().burst( Speck.factory( Speck.STAR ), 4 );
				}
				break;
			case SHUFFLE:     //카드 섞기: 보이는 적을 층 어딘가로 흩어 버림 (보스·움직이지 않는 적 제외)
				Sample.INSTANCE.play( Assets.Sounds.TELEPORT );
				for (Char c : foes){
					if (Char.hasProp( c, Char.Property.BOSS ) || Char.hasProp( c, Char.Property.MINIBOSS )
							|| Char.hasProp( c, Char.Property.IMMOVABLE )) continue;
					ScrollOfTeleportation.teleportChar( c );
				}
				break;
			case FIREWORKS: { //잭팟 폭죽: 가장 가까운 적 둘레 한 칸에 터짐 (영웅·동료는 안 다침)
				Char c = nearestEnemy( hero );
				if (c == null) break;
				int at = c.pos;
				Sample.INSTANCE.play( Assets.Sounds.BLAST );
				CellEmitter.center( at ).burst( BlastParticle.FACTORY, 24 );
				CellEmitter.get( at ).burst( Speck.factory( Speck.STAR ), 10 );
				for (int o : PathFinder.NEIGHBOURS9){
					Char x = Actor.findChar( at + o );
					if (x == null || x == hero || x.alignment == Char.Alignment.ALLY) continue;
					hit( x, trickDmg( 4, 8, mult ) );
				}
				break;
			}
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
				enemy.sprite.showStatus( Kind.CRIT.color, Messages.get( RouletteSpins.class, "crit" ) );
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
		protected abstract Kind sector();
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
		protected Kind sector(){ return Kind.POWER; }
		protected int iconIndex(){ return BuffIndicator.WEAPON; }
	}
	public static class Swift extends Boon {
		protected Kind sector(){ return Kind.SWIFT; }
		protected int iconIndex(){ return BuffIndicator.HASTE; }
	}
	public static class Focus extends Boon {
		protected Kind sector(){ return Kind.FOCUS; }
		protected int iconIndex(){ return BuffIndicator.MARK; }
	}
	public static class Dodge extends Boon {
		protected Kind sector(){ return Kind.DODGE; }
		protected int iconIndex(){ return BuffIndicator.SHADOWS; }
	}
	public static class Crit extends Boon {
		protected Kind sector(){ return Kind.CRIT; }
		protected int iconIndex(){ return BuffIndicator.BLESS; }
	}
	public static class Leech extends Boon {
		protected Kind sector(){ return Kind.LEECH; }
		protected int iconIndex(){ return BuffIndicator.HEART; }
	}

}
