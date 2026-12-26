/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 왕도의 기사: 체력이 다하면 죽지 않고 무릎을 꿇음(전투 불능). 붙어서 공격하면 죽일지 묻고, 10턴을 내버려 두면 귀환의 주문서로 돌아감. 검을 든 기사는 가끔 방패로 막음
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corruption;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LuckyChips;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.journal.Bestiary;
import com.shatteredpixel.shatteredpixeldungeon.levels.CitadelLevel;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CitadelSprites;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions;
import com.watabou.noosa.Game;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.tweeners.AlphaTweener;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.Random;

public class RoyalKnight extends Mob implements CitadelSprites.Fallen {

	public static final int KNEEL = 10;

	{
		spriteClass = CitadelSprites.Swordsman.class;

		HP = HT = 110;
		defenseSkill = 24;

		EXP = 14;
		maxLvl = 30;

		WANDERING = new Patrol();
	}

	public int post = -1;               //지키는 자리 (순찰은 이 둘레에서만)
	private boolean downed = false;     //전투 불능
	private boolean finished = false;   //숨통이 끊김
	private int kneel = 0;

	public boolean downed(){ return downed; }

	@Override
	public int damageRoll() { return Random.NormalIntRange( 26, 38 ); }

	@Override
	public int attackSkill( Char target ) { return 38; }

	@Override
	public int drRoll() { return super.drRoll() + Random.NormalIntRange( 0, 16 ); }

	@Override
	public int defenseProc( Char enemy, int damage ) {
		if (shield() && !downed && paralysed == 0 && Random.Int( 4 ) == 0){
			damage /= 2;
			if (sprite instanceof CitadelSprites.Swordsman) ((CitadelSprites.Swordsman) sprite).block();
			if (Dungeon.level.heroFOV[pos]) Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 0.7f, 0.8f );
		}
		return super.defenseProc( enemy, damage );
	}

	protected boolean shield(){ return true; }

	@Override
	public void notice() {
		super.notice();
		if (Dungeon.level.heroFOV[pos] && Random.Int( 3 ) == 0) yell( Messages.get( RoyalKnight.class, "notice_" + Random.IntRange( 1, 4 ) ) );
	}

	// ───── 순찰 ─────

	private class Patrol extends Mob.Wandering {
		@Override
		protected int randomDestination() {
			if (post == -1) return super.randomDestination();
			for (int i = 0; i < 30; i++){
				int c = post + Random.IntRange( -6, 6 ) + Random.IntRange( -5, 5 ) * Dungeon.level.width();
				if (c > 0 && c < Dungeon.level.length() && Dungeon.level.insideMap( c ) && Dungeon.level.passable[c] && Dungeon.level.distance( post, c ) <= 6) return c;
			}
			return post;
		}
	}

	// ───── 전투 불능 ─────

	private boolean yields(){
		return !finished && alignment == Alignment.ENEMY && buff( Corruption.class ) == null && buff( TamerPartner.Bond.class ) == null;
	}

	@Override
	public boolean isAlive() {
		if (HP <= 0 && !downed && yields()) kneelDown();
		if (downed && !finished) HP = Math.max( 1, HP );
		return super.isAlive();
	}

	private void kneelDown(){
		downed = true;
		kneel = KNEEL;
		HP = 1;
		for (Buff b : buffs()) b.detach();
		alignment = Alignment.NEUTRAL;
		state = PASSIVE;
		enemy = null;
		reward( this );
		if (sprite != null){
			sprite.hideEmo();
			if (sprite instanceof CitadelSprites.Kneeling) ((CitadelSprites.Kneeling) sprite).kneel();
			sprite.showStatus( CharSprite.NEUTRAL, Messages.get( RoyalKnight.class, "downed" ) );
		}
		if (Dungeon.level.heroFOV[pos]) GLog.i( Messages.get( RoyalKnight.class, "kneel", Messages.titleCase( name() ) ) );
		next();   //제 공격 동작이 끊겼으면 그 끝을 기다리던 차례를 넘김
	}

	//쓰러뜨린 몫은 무릎을 꿇을 때 받음 (Mob.destroy 와 같은 셈)
	static void reward( Mob mob ){
		Hero hero = Dungeon.hero;
		if (hero == null || !hero.isAlive()) return;
		Bestiary.setSeen( mob.getClass() );
		Bestiary.countEncounter( mob.getClass() );
		int cap = Dungeon.depth >= Hero.DEEP_BONUS_DEPTH ? mob.maxLvl + Hero.maxLevel() - Hero.MAX_LEVEL : mob.maxLvl;
		int exp = hero.lvl <= cap && hero.lvl < Hero.maxLevel() + 1 ? mob.EXP : 0;
		if (exp > 0) hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( exp ), FloatingText.EXPERIENCE );
		LuckyChips.onEnemySlain( mob );
		hero.earnExp( exp, mob.getClass() );
		TamerPartner.shareExp( mob );
	}

	@Override
	protected boolean act() {
		if (!downed) return super.act();
		if (--kneel < 0) recall();
		else spend( TICK );
		return true;
	}

	@Override
	public synchronized boolean add( Buff buff ) {
		return !downed && super.add( buff );
	}

	@Override
	public boolean isInvulnerable( Class effect ) {
		return downed && !finished || super.isInvulnerable( effect );
	}

	@Override
	public int defenseSkill( Char enemy ) { return downed ? 0 : super.defenseSkill( enemy ); }

	@Override
	public boolean surprisedBy( Char enemy, boolean attacking ) { return !downed && super.surprisedBy( enemy, attacking ); }

	@Override
	public boolean reset() { return true; }

	//10턴이 지남: 주문서를 찢어 성으로 돌아감
	private void recall(){ recall( this ); }

	static void recall( Mob mob ){
		CitadelLevel.spared++;
		vanish( mob );
	}

	//빛과 함께 사라짐
	static void vanish( Mob mob ){
		final CharSprite s = mob.sprite;
		boolean seen = Dungeon.level.heroFOV[mob.pos];
		if (seen){
			GLog.i( Messages.get( RoyalKnight.class, "recall", Messages.titleCase( mob.name() ) ) );
			Sample.INSTANCE.play( Assets.Sounds.READ );
			Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 0.7f );
			CellEmitter.get( mob.pos ).start( Speck.factory( Speck.LIGHT ), 0.1f, 6 );
		}
		mob.destroy();
		if (s == null) return;
		if (!seen || s.parent == null) s.killAndErase();
		else s.parent.add( new AlphaTweener( s, 0, 0.6f ){
			@Override
			protected void onComplete() {
				super.onComplete();
				s.killAndErase();
			}
		} );
	}

	// ───── 숨통을 끊을지 물음 ─────

	@Override
	public boolean canInteract( Char c ) {
		return downed ? Dungeon.level.adjacent( pos, c.pos ) : super.canInteract( c );
	}

	@Override
	public boolean interact( Char c ) {
		if (!downed || c != Dungeon.hero) return super.interact( c );
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() {
				GameScene.show( new WndOptions( sprite(), Messages.titleCase( name() ), Messages.get( RoyalKnight.class, "ask" ),
						Messages.get( RoyalKnight.class, "kill" ), Messages.get( RoyalKnight.class, "leave" ) ){
					@Override
					protected void onSelect( int index ) {
						if (index == 0) execute();
					}
				} );
			}
		} );
		return true;
	}

	public void execute(){
		final Hero hero = Dungeon.hero;
		if (!downed || finished || !Actor.chars().contains( this ) || !hero.isAlive() || !Dungeon.level.adjacent( pos, hero.pos )) return;
		hero.busy();
		hero.sprite.attack( pos, new Callback() {
			@Override
			public void call() {
				finished = true;
				HP = 0;
				if (sprite != null) sprite.bloodBurstA( hero.sprite.center(), HT );
				Sample.INSTANCE.play( Assets.Sounds.HIT_STAB );
				CitadelLevel.slain++;
				Statistics.enemiesSlain++;
				Statistics.qualifiedForNoKilling = false;
				die( hero );
				GLog.n( Messages.get( RoyalKnight.class, "stirs" ) );
				hero.spendAndNext( hero.attackDelay() );
			}
		} );
	}

	@Override
	public String description() {
		String d = super.description();
		if (downed) d += "\n\n" + Messages.get( RoyalKnight.class, "desc_downed", kneel );
		return d;
	}

	// ───── 저장 ─────

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( "post", post );
		bundle.put( "downed", downed );
		bundle.put( "kneel", kneel );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		post = bundle.getInt( "post" );
		downed = bundle.getBoolean( "downed" );
		kneel = bundle.getInt( "kneel" );
		if (downed){
			alignment = Alignment.NEUTRAL;
			state = PASSIVE;
		}
	}
}
