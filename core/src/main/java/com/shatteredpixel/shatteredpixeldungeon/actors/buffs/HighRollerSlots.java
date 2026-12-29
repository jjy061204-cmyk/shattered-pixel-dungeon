/*
 * Shattered Pixel Dungeon 모드: 하이 롤러(도박사 두 번째 전직)의 슬롯머신
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.items.Gold;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndSlots;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.Visual;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//하이 롤러의 슬롯머신: 가진 금화를 걸고 릴 셋을 돌려 플래티넘 칩(Dungeon.platinum)을 얻음.
//플래티넘 칩은 도박사 전용 상점(WndPlatinumShop)에서만 씀. 오른쪽 아래 슬롯 버튼으로 엶
public class HighRollerSlots extends Buff implements ActionIndicator.Action {

	{
		type = buffType.POSITIVE;
		revivePersists = true;
	}

	public static final int WELCOME_PLATINUM = 20;
	public static final int[] BETS = { 50, 100, 250, 500 };
	//건 금화 10개당 기본 칩 1개 (배당 배율을 곱함)
	public static final int GOLD_PER_CHIP = 10;

	//릴 그림 (interfaces/slots.png 위에서부터 16칸씩) · 나올 무게 · 셋이 같을 때 배당
	public enum Symbol {
		CHERRY  ( 6,   5f ),
		BELL    ( 5,   8f ),
		BAR     ( 4,  10f ),
		CLOVER  ( 3,  20f ),
		SEVEN   ( 2,  40f ),
		PLATINUM( 1, 100f );

		public final int weight;
		public final float triple;
		Symbol( int weight, float triple ){ this.weight = weight; this.triple = triple; }

		public String title(){ return Messages.get( HighRollerSlots.class, "sym_" + name().toLowerCase( java.util.Locale.ENGLISH ) ); }

		public static Symbol roll(){
			int total = 0;
			for (Symbol s : values()) total += s.weight;
			int r = Random.Int( total );
			for (Symbol s : values()){
				if (r < s.weight) return s;
				r -= s.weight;
			}
			return CHERRY;
		}
	}

	public static final float PAIR = 0.7f, CHERRY_PAIR = 1.5f, ONE_CHERRY = 0.4f;

	public static float payout( Symbol a, Symbol b, Symbol c ){
		if (a == b && b == c) return a.triple;
		int ch = (a == Symbol.CHERRY ? 1 : 0) + (b == Symbol.CHERRY ? 1 : 0) + (c == Symbol.CHERRY ? 1 : 0);
		if (ch == 2) return CHERRY_PAIR;
		if (a == b || b == c || a == c) return PAIR;
		if (ch == 1) return ONE_CHERRY;
		return 0f;
	}

	public static class Result {
		public Symbol[] reels = new Symbol[3];
		public float mult;
		public int chips;
		public int cashback;
		public int bet;
	}

	private boolean welcomed = false;
	//도박사 전용 상점 구매 제한 기록 (물건@층, 물건#구역 → 산 수)
	private final java.util.HashMap<String, Integer> bought = new java.util.HashMap<>();
	public int bought( String key ){ return key == null || !bought.containsKey( key ) ? 0 : bought.get( key ); }
	public void addBought( String key ){ if (key != null) bought.put( key, bought( key ) + 1 ); }
	public int spins = 0;
	public int bestWin = 0;

	public void welcome(){
		if (!welcomed){
			welcomed = true;
			Dungeon.platinum += WELCOME_PLATINUM;
			GLog.p( Messages.get( this, "welcome", WELCOME_PLATINUM ) );
		}
		refreshButton();
	}

	public boolean canSpin( int bet ){
		return target instanceof Hero && ((Hero) target).ready && target.isAlive() && Dungeon.gold >= bet;
	}

	//금화를 걸고 바로 결과를 정함 (칩은 곧바로 들어오고, 창은 릴이 멈추는 모습만 보여 줌)
	public Result spin( int bet ){
		if (!canSpin( bet )) return null;
		Hero hero = (Hero) target;
		Dungeon.gold -= bet;

		Result r = new Result();
		r.bet = bet;
		for (int i = 0; i < 3; i++) r.reels[i] = Symbol.roll();
		r.mult = payout( r.reels[0], r.reels[1], r.reels[2] );
		r.chips = Math.round( bet / (float) GOLD_PER_CHIP * r.mult );
		Dungeon.platinum += r.chips;
		//캐시백: 꽝이면 건 금화의 15/30/45%를 돌려받음
		if (r.chips == 0){
			int pts = hero.pointsInTalent( Talent.CASHBACK );
			if (pts > 0){
				r.cashback = Math.round( bet * 0.15f * pts );
				Dungeon.gold += r.cashback;
			}
		}
		spins++;
		bestWin = Math.max( bestWin, r.chips );
		if (hero.sprite != null) hero.sprite.operate( hero.pos );
		hero.spendAndNext( 1f );
		return r;
	}

	// ---- 현상금 특성: 적을 쓰러뜨리면 15/30/45% 확률로 금화 ----

	public static void onEnemySlain( Mob m ){
		Hero hero = Dungeon.hero;
		if (hero == null || !hero.isAlive() || m == null) return;
		int pts = hero.pointsInTalent( Talent.BOUNTY );
		if (pts > 0 && Random.Float() < 0.15f * pts){
			Dungeon.level.drop( new Gold( 5 + 2 * Dungeon.depth + Random.Int( Dungeon.depth + 1 ) ), m.pos ).sprite.drop();
		}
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
		return HeroIcon.SLOTS;
	}

	@Override
	public Visual secondaryVisual() {
		BitmapText txt = new BitmapText( PixelScene.pixelFont );
		txt.text( Integer.toString( Dungeon.platinum ) );
		txt.hardlight( 0xD8F0FF );
		txt.measure();
		return txt;
	}

	@Override
	public int indicatorColor() {
		return 0x8A6A2E;
	}

	@Override
	public void doAction() {
		GameScene.show( new WndSlots( this ) );
	}

	@Override
	public String desc() {
		return Messages.get( this, "desc", Dungeon.platinum );
	}

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( "welcomed", welcomed );
		bundle.put( "spins", spins );
		bundle.put( "best", bestWin );
		String[] keys = bought.keySet().toArray( new String[0] );
		int[] vals = new int[keys.length];
		for (int i = 0; i < keys.length; i++) vals[i] = bought.get( keys[i] );
		bundle.put( "bought_k", keys );
		bundle.put( "bought_v", vals );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		welcomed = bundle.getBoolean( "welcomed" );
		spins = bundle.getInt( "spins" );
		bestWin = bundle.getInt( "best" );
		bought.clear();
		if (bundle.contains( "bought_k" )){
			String[] keys = bundle.getStringArray( "bought_k" );
			int[] vals = bundle.getIntArray( "bought_v" );
			for (int i = 0; i < keys.length && i < vals.length; i++) bought.put( keys[i], vals[i] );
		}
	}

	public static void playWin( float mult ){
		if (mult >= 20f) Sample.INSTANCE.play( Assets.Sounds.LEVELUP, 1f, 1.1f );
		else if (mult >= 5f) Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 0.8f );
		else if (mult > 0f) Sample.INSTANCE.play( Assets.Sounds.GOLD, 0.7f, 1.2f );
		else Sample.INSTANCE.play( Assets.Sounds.MISS, 0.7f, 0.8f );
	}
}
