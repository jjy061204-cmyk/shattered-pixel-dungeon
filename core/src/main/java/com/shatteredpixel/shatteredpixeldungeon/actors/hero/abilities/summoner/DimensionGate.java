/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 소환사 갑옷 능력 '이차원의 문' (12-26): 눈앞에 문을 열어 둠. 열려 있는 동안 매 턴 소환서 속 소환수의 허상이
 *  하나씩 튀어나와 가까운 적을 덮치고 사라짐 (소환서에 많이 담을수록 여러 모습이 나옴)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.summoner;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.ShatteredPixelDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.effects.PhantomRun;
import com.shatteredpixel.shatteredpixeldungeon.effects.Pushing;
import com.shatteredpixel.shatteredpixeldungeon.effects.VioletRingFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class DimensionGate extends ArmorAbility {

	{
		baseChargeUse = 35f;
	}

	public static final int TURNS = 8;
	public static final int REACH = 4;
	public static final float POWER = 0.6f;     //허상 하나의 피해 (소환수 공격력에 대한 비율)

	//허상이 준 피해
	public static class PhantomStrike {}

	@Override
	public String targetingPrompt(){
		return Messages.get( this, "prompt" );
	}

	@Override
	public int targetedPos( Char user, int dst ){
		return dst;
	}

	private static ArrayList<Mob> summons(){
		TamingCapsule cap = TamingCapsule.get();
		return cap == null ? new ArrayList<Mob>() : cap.partners();
	}

	@Override
	protected void activate( ClassArmor armor, Hero hero, Integer target ){
		if (target == null) return;
		if (!Dungeon.level.heroFOV[target] || !Dungeon.level.passable[target]){
			GLog.w( Messages.get( this, "bad_cell" ) );
			return;
		}
		if (summons().isEmpty()){
			GLog.w( Messages.get( this, "no_summon" ) );
			return;
		}
		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();
		Invisibility.dispel();

		OpenGate old = hero.buff( OpenGate.class );
		if (old != null) old.detach();
		OpenGate g = new OpenGate();
		g.pos = target;
		g.depth = Dungeon.depth;
		g.branch = Dungeon.branch;
		g.attachTo( hero );
		VioletRingFX.circle( target );
		hero.sprite.zap( target );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 0.8f );
		Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 0.8f, 0.7f );

		//이차원의 인력: 문이 열리며 둘레의 적을 빨아들임
		int pull = hero.pointsInTalent( Talent.RIFT_PULL );
		if (pull > 0) g.pull( pull );
		hero.spendAndNext( Actor.TICK );
	}

	@Override
	public int icon(){ return HeroIcon.DIMENSION_GATE; }

	@Override
	public Talent[] talents(){
		return new Talent[]{ Talent.WIDER_GATE, Talent.POURING_LEGION, Talent.RIFT_PULL, Talent.HEROIC_ENERGY };
	}

	public static class OpenGate extends Buff {

		{
			type = buffType.POSITIVE;
		}

		private int pos, depth, branch, left = TURNS + 1;
		private VioletRingFX.Gate gate;
		private Object drawnOn;     //문을 그린 화면

		private int reach(){
			return REACH + ((Hero) target).pointsInTalent( Talent.WIDER_GATE );
		}

		private boolean here(){
			return Dungeon.depth == depth && Dungeon.branch == branch;
		}

		private boolean seen( Char ch ){
			return new Ballistica( pos, ch.pos, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID ).collisionPos == ch.pos;
		}

		private void pull( int cells ){
			java.util.HashSet<Integer> taken = new java.util.HashSet<>();   //끌려오는 동안에는 아직 비어 보이므로 따로 적어 둠 (둘이 한 칸에 겹치던 것)
			for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
				if (m.alignment != Char.Alignment.ENEMY || !m.isAlive() || m.pos == pos || Dungeon.level.distance( m.pos, pos ) > cells + 1) continue;
				if (Char.hasProp( m, Char.Property.IMMOVABLE ) || Char.hasProp( m, Char.Property.BOSS ) || !seen( m )) continue;
				//문 쪽으로 가장 가까이 갈 수 있는 빈칸
				Ballistica path = new Ballistica( m.pos, pos, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID );
				int to = m.pos;
				for (int i = 1; i <= Math.min( cells, path.dist ); i++){
					int c = path.path.get( i );
					if (c == pos || taken.contains( c ) || Actor.findChar( c ) != null || !(Dungeon.level.passable[c] || Dungeon.level.avoid[c])
							|| (Char.hasProp( m, Char.Property.LARGE ) && !Dungeon.level.openSpace[c])) break;
					to = c;
				}
				if (to == m.pos) continue;
				taken.add( to );
				final Mob who = m;
				final int at = to;
				Actor.add( new Pushing( m, m.pos, to, new Callback() {
					@Override
					public void call(){
						if (!who.isAlive() || Actor.findChar( at ) != null){
							if (who.sprite != null) who.sprite.place( who.pos );
							return;
						}
						who.pos = at;
						Dungeon.level.occupyCell( who );
					}
				} ) );
			}
		}

		@Override
		public boolean act(){
			if (--left <= 0 || !here()){
				detach();
				return true;
			}
			leap( 0 );
			if (Random.Float() < 0.2f * ((Hero) target).pointsInTalent( Talent.POURING_LEGION )) leap( 0.18f );
			spend( TICK );
			return true;
		}

		//허상 하나가 문에서 튀어나와 가장 가까운 적을 덮침
		private void leap( float delay ){
			ArrayList<Mob> pool = summons();
			if (pool.isEmpty()) return;
			Mob prey = null;
			for (Mob m : Dungeon.level.mobs){
				if (m.alignment != Char.Alignment.ENEMY || !m.isAlive() || m.invisible > 0 || m.state == m.PASSIVE) continue;
				if (Dungeon.level.distance( m.pos, pos ) > reach() || !seen( m )) continue;
				if (prey == null || Dungeon.level.distance( m.pos, pos ) < Dungeon.level.distance( prey.pos, pos )) prey = m;
			}
			if (prey == null) return;
			Mob form = Random.element( pool );
			int dmg = Math.max( 1, Math.round( form.damageRoll() * TamerPartner.bond( form ).dmgMul() * POWER ) );

			if (gate != null && gate.parent != null && (Dungeon.level.heroFOV[pos] || Dungeon.level.heroFOV[prey.pos])){
				PointF to = DungeonTilemap.tileCenterToWorld( prey.pos );
				to.y += DungeonTilemap.SIZE * 0.35f;
				PointF from = gate.mouth();
				new PhantomRun( form.sprite() ).ghostly( 0xA8A0FF, 0.85f ).delay( delay )
						.path( from, to, 0.14f + PointF.distance( from, to ) / 260f, 9f ).show();
				prey.sprite.emitter().burst( ShadowParticle.UP, 3 );
			}
			prey.damage( Math.max( 0, dmg - prey.drRoll() / 2 ), new PhantomStrike() );
			if (Dungeon.level.heroFOV[prey.pos]) Sample.INSTANCE.playDelayed( Assets.Sounds.HIT_MAGIC, delay + 0.1f, 0.7f, Random.Float( 0.9f, 1.15f ) );
		}

		@Override
		public void fx( boolean on ){
			if (!on){
				if (gate != null) gate.close();
				gate = null;
				return;
			}
			Game.runOnRenderThread( new Callback() {
				@Override
				public void call(){
					if (target == null || target.buff( OpenGate.class ) != OpenGate.this || !here() || !(ShatteredPixelDungeon.scene() instanceof GameScene)) return;
					if (gate != null && gate.parent != null && gate.exists && drawnOn == Game.scene()) return;
					drawnOn = Game.scene();
					gate = new VioletRingFX.Gate( pos );
				}
			} );
		}

		@Override
		public int icon(){ return BuffIndicator.TIME; }

		@Override
		public void tintIcon( Image icon ){ icon.hardlight( 0.65f, 0.5f, 1.4f ); }

		@Override
		public float iconFadePercent(){ return Math.max( 0, (TURNS - left) / (float) TURNS ); }

		@Override
		public String iconTextDisplay(){ return Integer.toString( left ); }

		@Override
		public String desc(){ return Messages.get( this, "desc", left ); }

		private static final String POS = "pos", DEPTH = "depth", BRANCH = "branch", LEFT = "left";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			bundle.put( POS, pos );
			bundle.put( DEPTH, depth );
			bundle.put( BRANCH, branch );
			bundle.put( LEFT, left );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			pos = bundle.getInt( POS );
			depth = bundle.getInt( DEPTH );
			branch = bundle.getInt( BRANCH );
			left = bundle.getInt( LEFT );
		}
	}
}
