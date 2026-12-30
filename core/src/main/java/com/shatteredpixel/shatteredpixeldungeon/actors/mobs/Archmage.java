/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 마도사의 10층 보스 '갇힌 대마법사' (12-25): 텐구 대신 감옥에 갇혀 있음. 마나 회로와 서클이 망가져 마법이 폭주함
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Challenges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.InvertedStrike;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.items.SchoolGrimoire;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.glyphs.AntiMagic;
import com.shatteredpixel.shatteredpixeldungeon.levels.PrisonBossLevel;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ArchmageSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.HashSet;

//싸움의 흐름은 텐구의 방(PrisonBossLevel)을 그대로 씀
// - 1단계: 감방 한가운데 쇠사슬에 묶여 움직이지 못함 / 체력 절반: 쇠사슬이 끊어지며 감옥이 무너짐 / 2단계: 넓은 방에서 블링크하며 싸움
// - 모든 공격은 칸을 표시한 뒤에 터짐 (피할 칸을 하나는 남김). 큰 마법을 쓴 뒤에는 마나가 역류해 한 턴 멈춤 — 공격할 틈
// - 마나 아머: 마법 피해를 한 번 막고 사라짐 (블링크할 때마다 다시 두름)
public class Archmage extends Tengu {

	{
		spriteClass = ArchmageSprite.class;
		HUNTING = new Casting();
	}

	//주문 피해: 마도사의 마나 아머로 막을 수 있음
	public static class RawMagic {}
	//불 속성인 주문 피해 (이끼 낀 반지가 더 크게 받음)
	public static class RawFire extends RawMagic {}

	private int backlash = 0;       //남은 역류 턴
	private int turnsToBig = 3;     //큰 마법까지 남은 시전
	private int ringStep = 0;       //무너지는 서클: 다음에 터질 고리
	private int last = -1;

	public boolean freed(){
		return !(Dungeon.level instanceof PrisonBossLevel) || HP <= HT / 2;
	}

	@Override
	protected boolean canAttack( Char enemy ){ return false; }

	private static int dmgMin(){ return 8; }
	private static int dmgMax(){ return Dungeon.isChallenged( Challenges.STRONGER_BOSSES ) ? 18 : 15; }

	private void strike( InvertedStrike.Kind kind, HashSet<Integer> cells, float mult ){
		for (int c : new ArrayList<>( cells )) if (!Dungeon.level.insideMap( c ) || Dungeon.level.solid[c]) cells.remove( c );
		int mul = InvertedDungeon.on() ? 2 : 1;
		InvertedStrike.aim( this, kind, cells, Math.round( dmgMin() * mult * mul ), Math.round( dmgMax() * mult * mul ), 0, Archmage.class );
	}

	private void say( String key ){
		if (sprite != null) sprite.showStatus( CharSprite.WARNING, Messages.get( Archmage.class, key ) );
	}

	private class Casting extends Mob.Hunting {
		@Override
		public boolean act( boolean enemyInFOV, boolean justAlerted ){
			enemySeen = enemyInFOV;
			Char h = Dungeon.hero;
			if (h.isAlive()) enemy = h;
			if (backlash > 0){
				backlash--;
				say( "backlash" );
				if (sprite != null) MageFX.motes( sprite, 6, 0x6CC8FF );
				spend( TICK );
				return true;
			}
			//앞서 표시한 마법이 터질 때까지는 다음 마법을 겹치지 않음
			if (buff( InvertedStrike.class ) != null || !h.isAlive() || h.invisible > 0 || Dungeon.level.distance( pos, h.pos ) > 12){
				spend( TICK );
				return true;
			}
			target = h.pos;
			sprite.turnTo( pos, h.pos );
			cast( h );
			spend( TICK );
			return true;
		}
	}

	private void cast( Char h ){
		sprite.zap( h.pos );
		boolean two = freed();
		if (two && ringStep > 0){
			collapse();
			return;
		}
		if (--turnsToBig <= 0){
			turnsToBig = two ? 3 : 4;
			if (two && Random.Int( 2 ) == 0) collapse();
			else overload( h );
			return;
		}
		int pick;
		do pick = Random.Int( 3 ); while (pick == last);
		last = pick;
		switch (pick){
			case 0:  bolt( h ); break;
			case 1:  rune( h ); break;
			default: cross( h ); break;
		}
	}

	//마탄: 영웅 쪽으로 곧게 뻗는 줄
	private void bolt( Char h ){
		Ballistica b = new Ballistica( pos, h.pos, Ballistica.STOP_SOLID );
		HashSet<Integer> cells = new HashSet<>( b.subPath( 1, b.dist ) );
		strike( InvertedStrike.Kind.ARCANE, cells, 1f );
	}

	//룬 폭발: 영웅 둘레 3x3
	private void rune( Char h ){
		HashSet<Integer> cells = new HashSet<>();
		for (int n : PathFinder.NEIGHBOURS9) cells.add( h.pos + n );
		strike( InvertedStrike.Kind.ARCANE, cells, 1f );
	}

	//교차하는 회로: 영웅을 지나는 가로·세로 줄 또는 두 대각선
	private void cross( Char h ){
		HashSet<Integer> cells = new HashSet<>();
		int w = Dungeon.level.width();
		int[] dirs = Random.Int( 2 ) == 0 ? new int[]{ 1, -1, w, -w } : new int[]{ 1 + w, 1 - w, -1 + w, -1 - w };
		cells.add( h.pos );
		for (int d : dirs){
			int c = h.pos;
			for (int i = 0; i < 6; i++){
				c += d;
				if (!Dungeon.level.insideMap( c ) || Dungeon.level.solid[c]) break;
				cells.add( c );
			}
		}
		strike( InvertedStrike.Kind.ARCANE, cells, 1f );
	}

	//원소 폭주: 영웅 둘레에 흩어진 불·얼음·번개. 끝나면 역류
	private void overload( Char h ){
		say( "overload" );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 0.8f );
		HashSet<Integer> cells = new HashSet<>();
		boolean[] open = new boolean[Dungeon.level.length()];
		for (int i = 0; i < open.length; i++) open[i] = !Dungeon.level.solid[i];
		PathFinder.buildDistanceMap( h.pos, open, 3 );
		for (int i = 0; i < open.length; i++) if (PathFinder.distance[i] <= 3 && i != pos && Random.Int( 100 ) < 55) cells.add( i );
		cells.add( h.pos );
		InvertedStrike.Kind k = Random.oneOf( InvertedStrike.Kind.FIRE, InvertedStrike.Kind.ICE, InvertedStrike.Kind.STORM );
		strike( k, cells, 0.9f );
		backlash = 2;
	}

	//무너지는 서클: 대마법사를 둘러싼 고리가 한 겹 걸러 하나씩 터지고, 다음에는 남은 고리가 터짐 (2단계). 한 걸음 옆 고리로 옮기면 피함
	private void collapse(){
		if (ringStep == 0){
			say( "collapse" );
			Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 0.6f );
			ringStep = 2;
		} else ringStep--;
		boolean outer = ringStep == 2;
		HashSet<Integer> cells = new HashSet<>();
		int w = Dungeon.level.width();
		for (int i = 0; i < Dungeon.level.length(); i++){
			if (Dungeon.level.solid[i] || i == pos) continue;
			int d = Math.max( Math.abs( i % w - pos % w ), Math.abs( i / w - pos / w ) );
			if (d <= 7 && d % 2 == (outer ? 1 : 0)) cells.add( i );
		}
		strike( outer ? InvertedStrike.Kind.ARCANE : InvertedStrike.Kind.CIRCLE, cells, 1.2f );
		if (!outer){
			ringStep = 0;
			backlash = 2;
		}
	}

	// ── 텐구가 뛰어다니던 순간
	@Override
	protected void jump(){
		if (!isAlive()) return;
		ringStep = 0;
		if (!freed()){
			//1단계: 묶인 채 마력이 터져 나옴 — 둘레를 표시한 뒤 터뜨림
			say( "surge" );
			HashSet<Integer> cells = new HashSet<>();
			for (int n : PathFinder.NEIGHBOURS8) cells.add( pos + n );
			for (InvertedStrike s : buffs( InvertedStrike.class )) s.detach();
			strike( InvertedStrike.Kind.ARCANE, cells, 1f );
			backlash = 0;
			return;
		}
		//2단계: 블링크. 떠난 자리에 룬을 남기고 마나 아머를 다시 두름
		int from = pos, to = -1;
		for (int tries = 0; tries < 200 && to < 0; tries++){
			int c = Random.Int( Dungeon.level.length() );
			if (Dungeon.level.solid[c] || !Dungeon.level.passable[c] || Actor.findChar( c ) != null || Dungeon.level.heaps.get( c ) != null) continue;
			int d = Dungeon.level.distance( c, Dungeon.hero.pos );
			if (d >= 4 && d <= 7 && Dungeon.level.distance( c, from ) >= 4) to = c;
		}
		backlash = 0;
		if (to < 0) return;
		if (Dungeon.level.heroFOV[from]) MageFX.play( com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet.A_BLINK, sprite.center() );
		sprite.move( from, to );
		move( to );
		if (Dungeon.level.heroFOV[to]) CellEmitter.get( to ).burst( Speck.factory( Speck.LIGHT ), 6 );
		Sample.INSTANCE.play( Assets.Sounds.TELEPORT );
		HashSet<Integer> cells = new HashSet<>();
		for (int n : PathFinder.NEIGHBOURS9) cells.add( from + n );
		for (InvertedStrike s : buffs( InvertedStrike.class )) s.detach();
		strike( InvertedStrike.Kind.ARCANE, cells, 1f );
		Buff.affect( this, Ward.class );
	}

	//마나 아머: 마법 피해를 한 번 막고 사라짐
	public static class Ward extends Buff {
		{ type = buffType.POSITIVE; announced = true; }
		@Override public int icon(){ return BuffIndicator.ARMOR; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0.35f, 0.75f, 1.4f ); }
		@Override public void fx( boolean on ){
			if (on) target.sprite.add( CharSprite.State.SHIELDED );
			else target.sprite.remove( CharSprite.State.SHIELDED );
		}
	}

	@Override
	public void damage( int dmg, Object src ){
		Ward w = buff( Ward.class );
		if (w != null && dmg > 0 && AntiMagic.RESISTS.contains( src.getClass() )){
			w.detach();
			if (sprite != null) sprite.showStatus( CharSprite.NEUTRAL, Messages.get( Archmage.class, "warded" ) );
			Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 1f, 0.7f );
			return;
		}
		super.damage( dmg, src );
	}

	@Override
	protected void dropReward(){
		if (!com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isMagus( Dungeon.hero )) super.dropReward();   //테스터가 다른 영웅으로 불러낸 경우
		else if (Dungeon.hero.subClass == HeroSubClass.NONE) Dungeon.level.drop( new SchoolGrimoire(), pos ).sprite.drop();
	}

	private static final String BACKLASH = "backlash", BIG = "to_big", RING = "ring_step";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( BACKLASH, backlash );
		bundle.put( BIG, turnsToBig );
		bundle.put( RING, ringStep );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		backlash = bundle.getInt( BACKLASH );
		turnsToBig = bundle.contains( BIG ) ? bundle.getInt( BIG ) : 3;
		ringStep = bundle.getInt( RING );
	}
}
