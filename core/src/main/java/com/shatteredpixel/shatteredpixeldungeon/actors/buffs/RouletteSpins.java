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

//하이 롤러의 룰렛. 적 10마리를 쓰러뜨릴 때마다 1번 돌림 (세는 방법은 운명의 딜러의 행운 칩과 같음)
// - 보스를 쓰러뜨리면 1번, 전직하면 기념으로 1번
// - 오른쪽 아래 룰렛 버튼 → 판이 돌고, 누른 순간 바늘 아래 칸의 전투 버프를 받음 (나쁜 칸 없음)
public class RouletteSpins extends Buff implements ActionIndicator.Action {

	{
		type = buffType.POSITIVE;
		revivePersists = true;
	}

	public static final int KILLS_PER_SPIN = 10;
	public static final float TIME_TO_SPIN = 1f;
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

	public int spins = 0;
	public int kills = 0;
	private boolean welcomed = false;

	// ---- 특성 ----

	//침착한 손: 판이 15/30/45% 느리게 돎
	public static float wheelSpeed( Hero hero ){
		float base = 280f;   //초당 도
		return base * (1f - 0.15f * (hero == null ? 0 : hero.pointsInTalent( Talent.STEADY_HAND )));
	}

	//더블 다운: 룰렛 버프 지속 시간·보호막 +25/50/75%
	public static float boonMult( Hero hero ){
		return 1f + 0.25f * (hero == null ? 0 : hero.pointsInTalent( Talent.DOUBLE_DOWN ));
	}

	// ---- 횟수 얻기 ----

	private static boolean isRoller( Hero hero ){
		return hero != null && hero.isAlive() && hero.subClass == HeroSubClass.HIGH_ROLLER;
	}

	public static void onEnemySlain( Mob m ){
		Hero hero = Dungeon.hero;
		if (!isRoller( hero ) || !LuckyChips.countsForChips( m )) return;
		//보스 방이 잠긴 동안에는 졸개를 세지 않음 (보스는 따로 1번)
		if (!Regeneration.regenOn()) return;
		RouletteSpins rs = Buff.affect( hero, RouletteSpins.class );
		int k = (hero.belongings.weapon() instanceof DealersRake
				|| hero.belongings.weapon() instanceof HouseOfFortune) ? 2 : 1;
		//렛 잇 라이드: 룰렛 버프가 걸린 동안의 처치는 1/3·2/3·모두 두 마리로 셈
		int ride = hero.pointsInTalent( Talent.LET_IT_RIDE );
		if (ride > 0 && hasBoon( hero ) && Random.Int( 3 ) < ride) k *= 2;
		rs.addKills( k );
	}

	public static void onBossSlain(){
		Hero hero = Dungeon.hero;
		if (!isRoller( hero )) return;
		Buff.affect( hero, RouletteSpins.class ).gain( 1 );
		GLog.p( Messages.get( RouletteSpins.class, "boss_spin" ) );
	}

	private void addKills( int k ){
		kills += k;
		int got = 0;
		while (kills >= KILLS_PER_SPIN){
			kills -= KILLS_PER_SPIN;
			got++;
		}
		if (got > 0) gain( got );
		else refreshButton();
	}

	public void gain( int n ){
		spins += n;
		if (target != null && target.sprite != null){
			target.sprite.showStatus( 0xFFD45A, Messages.get( this, "gain", n ) );
			target.sprite.emitter().burst( Speck.factory( Speck.STAR ), 4 );
		}
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 0.7f, 1.5f );
		refreshButton();
		if (ActionIndicator.action == this && ActionIndicator.instance != null){
			ActionIndicator.instance.flash();
		}
	}

	public void welcome(){
		if (!welcomed){
			welcomed = true;
			spins += 1;
			GLog.p( Messages.get( this, "welcome" ) );
		}
		refreshButton();
	}

	// ---- 돌리기 ----

	public boolean canSpin(){
		return spins > 0 && target instanceof Hero && ((Hero) target).ready && target.isAlive();
	}

	//바늘이 멈춘 칸의 버프를 줌. 잭팟은 서로 다른 버프 셋. 받은 칸 목록을 돌려줌
	public ArrayList<Sector> spin( Sector s ){
		if (!canSpin()) return null;
		Hero hero = (Hero) target;
		spins--;

		ArrayList<Sector> got = new ArrayList<>();
		if (s == Sector.JACKPOT){
			ArrayList<Sector> pool = new ArrayList<>();
			for (Sector x : Sector.values()) if (x != Sector.JACKPOT) pool.add( x );
			Random.shuffle( pool );
			for (int i = 0; i < 3; i++) got.add( pool.get( i ) );
			GLog.p( Messages.get( this, "jackpot" ) );
			Sample.INSTANCE.play( Assets.Sounds.LEVELUP, 0.8f, 1.2f );
		} else {
			got.add( s );
		}

		float mult = boonMult( hero );
		for (Sector x : got){
			grant( hero, x, mult );
			GLog.p( Messages.get( this, "got", x.title(), x.effect() ) );
		}

		if (hero.sprite != null){
			hero.sprite.operate( hero.pos );
			hero.sprite.showStatus( got.size() > 1 ? Sector.JACKPOT.color : got.get( 0 ).color,
					got.size() > 1 ? Sector.JACKPOT.title() : got.get( 0 ).title() );
			hero.sprite.emitter().burst( Speck.factory( got.size() > 1 ? Speck.STAR : Speck.COIN ), got.size() > 1 ? 12 : 6 );
		}
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 0.9f );
		refreshButton();
		BuffIndicator.refreshHero();

		hero.spendAndNext( TIME_TO_SPIN );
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

	// ---- 행동 버튼 ----

	private boolean wantsButton(){
		return target instanceof Hero && target == Dungeon.hero && target.isAlive()
				&& ((Hero) target).subClass == HeroSubClass.HIGH_ROLLER;
	}

	public void refreshButton(){
		if (wantsButton()){
			if (ActionIndicator.action != this) ActionIndicator.setAction( this );
			else ActionIndicator.refresh();
		} else if (ActionIndicator.action == this){
			ActionIndicator.clearAction( this );
		}
	}

	@Override
	public boolean act() {
		if (ActionIndicator.action == null) refreshButton();
		spend( TICK );
		return true;
	}

	@Override
	public void fx( boolean on ) {
		if (on) refreshButton();
	}

	@Override
	public void detach() {
		super.detach();
		ActionIndicator.clearAction( this );
	}

	@Override
	public String actionName() {
		return Messages.get( this, "action_name" );
	}

	@Override
	public int actionIcon() {
		return HeroIcon.ROULETTE;
	}

	@Override
	public Visual secondaryVisual() {
		BitmapText txt = new BitmapText( PixelScene.pixelFont );
		txt.text( Integer.toString( spins ) );
		txt.hardlight( spins > 0 ? 0xFFE080 : 0x999999 );
		txt.measure();
		return txt;
	}

	@Override
	public int indicatorColor() {
		return spins > 0 ? 0x2E8A4A : 0x40504A;
	}

	@Override
	public void doAction() {
		GameScene.show( new WndRoulette( this ) );
	}

	// ---- 버프 정보 (아이콘은 따로 띄우지 않음: 버튼에 횟수가 보임) ----

	@Override
	public String desc() {
		return Messages.get( this, "desc", spins, kills, KILLS_PER_SPIN );
	}

	// ---- 저장 ----

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( "spins", spins );
		bundle.put( "kills", kills );
		bundle.put( "welcomed", welcomed );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		spins = bundle.getInt( "spins" );
		kills = bundle.getInt( "kills" );
		welcomed = bundle.getBoolean( "welcomed" );
	}
}
