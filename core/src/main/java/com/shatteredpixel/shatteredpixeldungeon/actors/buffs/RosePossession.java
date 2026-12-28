/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 유물수집가의 말린 장미 '빙의' (12-26): 유령이 적의 몸에 깃들어, 잠시 그 몸으로 모험가의 편에서 싸움
 *  시간이 다 되거나 몸이 쓰러지면 유령이 그 자리에서 빠져나옴. 몸은 다시 적으로 돌아감 (전리품·경험치도 그대로)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.ShatteredPixelDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShaftParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;

public class RosePossession extends AllyBuff {

	public static final int REACH = 6;       //유령이 뛰어들 수 있는 거리

	{
		type = buffType.POSITIVE;
	}

	private DriedRose.GhostHero ghost;
	private int left = 0, full = 1;
	private Mob.AiState wander;              //몸이 원래 돌아다니던 방식

	public static int duration( int roseLevel ){
		return 10 + roseLevel;
	}

	public static boolean can( DriedRose.GhostHero ghost, Char ch ){
		return ghost != null && ghost.isAlive() && ghost.sprite != null
				&& ch instanceof Mob && ch.isAlive() && ch.alignment == Char.Alignment.ENEMY
				&& Dungeon.level.heroFOV[ch.pos]
				&& Dungeon.level.distance( ghost.pos, ch.pos ) <= REACH
				&& !Char.hasProp( ch, Char.Property.BOSS ) && !Char.hasProp( ch, Char.Property.MINIBOSS )
				&& !Char.hasProp( ch, Char.Property.IMMOVABLE )
				&& ((Mob) ch).state != ((Mob) ch).PASSIVE
				&& !ch.isImmune( RosePossession.class );
	}

	//지금 이 층에서 유령이 깃든 몸 (없으면 null)
	public static RosePossession current(){
		if (Dungeon.level == null) return null;
		for (Mob m : Dungeon.level.mobs){
			RosePossession p = m.buff( RosePossession.class );
			if (p != null && p.ghost != null) return p;
		}
		return null;
	}

	public static DriedRose.GhostHero heldGhost(){
		RosePossession p = current();
		return p == null ? null : p.ghost;
	}

	public static void enter( DriedRose.GhostHero ghost, Mob body, int turns ){
		if (ghost.sprite != null && ghost.sprite.visible){
			CellEmitter.get( ghost.pos ).start( Speck.factory( Speck.LIGHT ), 0.2f, 3 );
			CellEmitter.get( body.pos ).start( ShaftParticle.FACTORY, 0.3f, 4 );
		}
		Actor.remove( ghost );
		if (ghost.sprite != null) ghost.sprite.killAndErase();
		ghost.sprite = null;
		Dungeon.level.mobs.remove( ghost );
		ghost.clearTime();
		ghost.clearDefensingPos();

		body.clearEnemy();
		RosePossession p = Buff.affect( body, RosePossession.class );
		p.ghost = ghost;
		p.left = p.full = turns;
		forget( body );
		Sample.INSTANCE.play( Assets.Sounds.GHOST );
	}

	//이 몸을 노리던 이들이 다시 상대를 고르게 함
	private static void forget( Mob body ){
		for (Mob m : Dungeon.level.mobs) if (m != body && m.isTargeting( body )) m.clearEnemy();
	}

	@Override
	public boolean attachTo( Char target ){
		if (super.attachTo( target )){
			if (target instanceof Mob){
				Mob m = (Mob) target;
				wander = m.WANDERING;
				m.tame();   //적이 없으면 모험가 곁으로
			}
			return true;
		}
		return false;
	}

	@Override
	public boolean act(){
		if (--left <= 0){
			detach();
			return true;
		}
		spend( TICK );
		return true;
	}

	//몸이 쓰러짐 (Mob.die): 먼저 빠져나와야 전리품과 경험치를 제대로 얻음
	public static void onBodyFallen( Mob body ){
		RosePossession p = body.buff( RosePossession.class );
		if (p != null) p.detach();
	}

	//모험가가 층을 떠남 (Mob.holdAllies): 유령을 몸에서 꺼내 함께 데려감
	public static void leaveFloor( Level level ){
		for (Mob m : level.mobs.toArray( new Mob[0] )){
			RosePossession p = m.buff( RosePossession.class );
			if (p != null) p.detach();
		}
	}

	@Override
	public void detach(){
		Mob body = (Mob) target;
		DriedRose.GhostHero g = ghost;
		ghost = null;
		super.detach();
		//깃든 동안 타락시켰다면 (다른 아군 버프가 걸려 있다면) 그대로 아군
		boolean stays = !body.buffs( AllyBuff.class ).isEmpty();
		if (!stays) body.alignment = Char.Alignment.ENEMY;
		if (wander != null){
			boolean was = body.state == body.WANDERING;
			body.WANDERING = wander;
			if (was) body.state = wander;
		}
		body.clearEnemy();
		forget( body );
		if (g != null) release( g, body );
		if (!stays && body.isAlive() && Dungeon.hero != null && Dungeon.hero.isAlive() && Dungeon.level.distance( body.pos, Dungeon.hero.pos ) <= 8) body.aggro( Dungeon.hero );
	}

	private static void release( DriedRose.GhostHero g, Mob body ){
		int cell = -1;
		for (int n : PathFinder.NEIGHBOURS8){
			int c = body.pos + n;
			if (Actor.findChar( c ) == null && (Dungeon.level.passable[c] || Dungeon.level.avoid[c])
					&& (cell == -1 || Dungeon.level.distance( c, Dungeon.hero.pos ) < Dungeon.level.distance( cell, Dungeon.hero.pos ))) cell = c;
		}
		if (cell == -1) cell = body.isAlive() ? Mob.roomNear( Dungeon.level, body.pos ) : body.pos;
		g.pos = cell;
		GameScene.add( g );
		if (ShatteredPixelDungeon.scene() instanceof GameScene && Dungeon.level.heroFOV[cell]){
			CellEmitter.get( cell ).start( ShaftParticle.FACTORY, 0.3f, 4 );
			CellEmitter.get( cell ).start( Speck.factory( Speck.LIGHT ), 0.2f, 3 );
			Sample.INSTANCE.play( Assets.Sounds.GHOST );
		}
		DriedRose rose = Dungeon.hero.belongings.getItem( DriedRose.class );
		if (rose != null) rose.onPossessionEnd();
	}

	@Override
	public void fx( boolean on ){
		if (on) target.sprite.aura( 0xF0E8FF, 5 );
		else target.sprite.clearAura();
	}

	@Override
	public int icon(){ return BuffIndicator.CORRUPT; }

	@Override
	public void tintIcon( Image icon ){ icon.hardlight( 1.4f, 1.3f, 1.6f ); }

	@Override
	public float iconFadePercent(){ return Math.max( 0, (full - left) / (float) full ); }

	@Override
	public String iconTextDisplay(){ return Integer.toString( left ); }

	@Override
	public String desc(){ return Messages.get( this, "desc", left ); }

	private static final String GHOST = "ghost", LEFT = "left", FULL = "full";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		if (ghost != null) bundle.put( GHOST, ghost );
		bundle.put( LEFT, left );
		bundle.put( FULL, full );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		if (bundle.contains( GHOST )) ghost = (DriedRose.GhostHero) bundle.get( GHOST );
		left = bundle.getInt( LEFT );
		full = Math.max( 1, bundle.getInt( FULL ) );
	}
}
