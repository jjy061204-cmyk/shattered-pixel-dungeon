/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 테이머 갑옷 능력 '짐승 떼의 질주' (12-26): 지금까지 길들인 동료가 모두 뛰쳐나와 한 줄기로 휩쓸고 지나감
 *  쓰러져 쉬는 동료만 빼고 캡슐 안팎의 모두가 달리므로, 동료를 많이 모을수록 셈
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.PhantomRun;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;

import java.util.ArrayList;
import java.util.LinkedHashSet;

public class Stampede extends ArmorAbility {

	{
		baseChargeUse = 35f;
	}

	public static final int LENGTH = 6;
	public static final float EACH = 0.35f;    //동료 하나가 주는 피해 (제 공격력에 대한 비율)

	//맞은 피해
	public static class Trampled {}

	@Override
	public String targetingPrompt(){
		return Messages.get( this, "prompt" );
	}

	@Override
	public int targetedPos( Char user, int dst ){
		return dst;
	}

	private static ArrayList<Mob> herd(){
		ArrayList<Mob> out = new ArrayList<>();
		TamingCapsule cap = TamingCapsule.get();
		if (cap != null) for (Mob m : cap.partners()) if (m.HP > 0 && TamerPartner.bond( m ) != null) out.add( m );
		return out;
	}

	@Override
	protected void activate( ClassArmor armor, final Hero hero, Integer target ){
		if (target == null) return;
		if (target == hero.pos){
			GLog.w( Messages.get( this, "self" ) );
			return;
		}
		ArrayList<Mob> herd = herd();
		if (herd.isEmpty()){
			GLog.w( Messages.get( this, "no_partner" ) );
			return;
		}

		//가운데 줄과 양옆 줄: 벽에 막히는 데까지
		int reach = LENGTH + hero.pointsInTalent( Talent.WIDE_HERD );
		Ballistica aim = new Ballistica( hero.pos, target, Ballistica.STOP_SOLID );
		final ArrayList<Integer> mid = new ArrayList<>();
		for (int c : aim.subPath( 1, Math.min( aim.dist, reach ) )) if (!Dungeon.level.solid[c]) mid.add( c );
		if (mid.isEmpty()){
			GLog.w( Messages.get( this, "blocked" ) );
			return;
		}
		int w = Dungeon.level.width();
		int last = mid.get( mid.size() - 1 );
		int dx = last % w - hero.pos % w, dy = last / w - hero.pos / w;
		int side = Math.abs( dx ) >= Math.abs( dy ) ? w : 1;     //가로로 달리면 위아래 줄, 세로로 달리면 좌우 줄
		final LinkedHashSet<Integer> ground = new LinkedHashSet<>( mid );
		for (int c : mid){
			if (Dungeon.level.insideMap( c + side ) && !Dungeon.level.solid[c + side]) ground.add( c + side );
			if (Dungeon.level.insideMap( c - side ) && !Dungeon.level.solid[c - side]) ground.add( c - side );
		}

		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();
		Invisibility.dispel();

		float power = 0;
		for (Mob m : herd) power += m.damageRoll() * TamerPartner.bond( m ).dmgMul() * EACH;
		final int damage = Math.max( 1, Math.round( power ) );
		final int knock = last;

		hero.busy();
		hero.sprite.zap( last, null );
		Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 1f, 1.1f );
		Sample.INSTANCE.playDelayed( Assets.Sounds.ROCKS, 0.2f, 1f, 1.2f );
		PixelScene.shake( 2, 0.7f );

		//달리는 모습: 한 마리씩 조금씩 늦게, 세 줄로 나눠
		float sec = 0.09f * mid.size() + 0.15f;
		PointF from = feet( hero.pos ), to = feet( last );
		float sx = side == 1 ? DungeonTilemap.SIZE * 0.8f : 0, sy = side == 1 ? 0 : DungeonTilemap.SIZE * 0.8f;
		int[] lane = { 0, -1, 1 };
		for (int i = 0; i < herd.size(); i++){
			float ox = sx * lane[i % 3], oy = sy * lane[i % 3];
			PhantomRun run = new PhantomRun( herd.get( i ).sprite() )
					.path( new PointF( from.x + ox, from.y + oy ), new PointF( to.x + ox, to.y + oy ), sec, 0 ).delay( 0.11f * i );
			//가운데쯤 지날 때 한꺼번에 밟힘 (첫 마리가 끝에 닿는 순간)
			if (i == 0) run.arrive( new Callback() {
				@Override
				public void call(){
					strike( hero, ground, damage, knock );
				}
			} );
			run.show();
		}
		int k = 0;
		for (int c : ground) if (k++ % 3 == 0) CellEmitter.get( c ).start( Speck.factory( Speck.DUST ), 0.2f, 3 );
	}

	private static PointF feet( int cell ){
		PointF p = DungeonTilemap.tileCenterToWorld( cell );
		p.y += DungeonTilemap.SIZE * 0.35f;
		return p;
	}

	private void strike( Hero hero, LinkedHashSet<Integer> ground, int damage, int last ){
		int hoof = hero.pointsInTalent( Talent.THUNDER_HOOVES );
		for (int c : ground){
			Char ch = Actor.findChar( c );
			if (ch == null || ch.alignment != Char.Alignment.ENEMY || !ch.isAlive()) continue;
			ch.damage( Math.max( 1, damage - ch.drRoll() ), new Trampled() );
			if (ch.sprite != null) ch.sprite.flash();
			if (!ch.isAlive()) continue;
			if (hoof > 0) Buff.prolong( ch, Cripple.class, 2f * hoof );
			if (!Char.hasProp( ch, Char.Property.IMMOVABLE )){
				Ballistica push = new Ballistica( hero.pos, ch.pos, Ballistica.MAGIC_BOLT );
				if (push.path.size() > push.dist + 1) WandOfBlastWave.throwChar( ch, new Ballistica( ch.pos, push.path.get( push.dist + 1 ), Ballistica.MAGIC_BOLT ), 2, true, true, this );
			}
		}
		Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 1f, 0.8f );

		//앞장서기: 떼가 지나간 길을 따라 테이머도 달려 나감
		int lead = 2 * hero.pointsInTalent( Talent.LEAD_THE_HERD );
		if (lead > 0 && !hero.rooted){
			Ballistica road = new Ballistica( hero.pos, last, Ballistica.STOP_SOLID );
			int goal = hero.pos;
			for (int c : road.subPath( 1, Math.min( road.dist, lead ) )){
				if (Dungeon.level.passable[c] && !Dungeon.level.avoid[c] && Actor.findChar( c ) == null) goal = c;
				else if (Dungeon.level.solid[c]) break;
			}
			if (goal != hero.pos){
				final int at = goal;
				hero.sprite.jump( hero.pos, at, 6, 0.25f, new Callback() {
					@Override
					public void call(){
						hero.move( at );
						hero.sprite.place( at );
						Dungeon.level.occupyCell( hero );
						Dungeon.observe();
						GameScene.updateFog();
						hero.spendAndNext( Actor.TICK );
					}
				} );
				return;
			}
		}
		hero.spendAndNext( Actor.TICK );
	}

	@Override
	public int icon(){ return HeroIcon.STAMPEDE; }

	@Override
	public Talent[] talents(){
		return new Talent[]{ Talent.WIDE_HERD, Talent.THUNDER_HOOVES, Talent.LEAD_THE_HERD, Talent.HEROIC_ENERGY };
	}
}
