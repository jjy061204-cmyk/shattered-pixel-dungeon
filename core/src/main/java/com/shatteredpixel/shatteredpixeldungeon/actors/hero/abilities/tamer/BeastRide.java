/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 테이머 갑옷 능력 '맹수 기승' (12-26): 동료의 등에 올라타 한 몸이 되어 달림
 *  받는 피해는 동료가 먼저 받고, 동료는 매 턴 닿는 적을 스스로 물어뜯음. 탈것은 그동안 캡슐에 든 것으로 침(잃어버릴 일이 없게)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.ShatteredPixelDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Hunger;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Levitation;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.Wound;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Game;
import com.watabou.noosa.Gizmo;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;

public class BeastRide extends ArmorAbility {

	{
		baseChargeUse = 35f;
	}

	public static final int TURNS = 15;
	public static final float SPEED = 1.5f;

	private static int turns( Hero hero ){ return TURNS + 3 * hero.pointsInTalent( Talent.LONG_RIDE ); }

	@Override
	protected void activate( ClassArmor armor, Hero hero, Integer target ){
		//타고 있으면 내림 (충전을 쓰지 않음)
		Riding now = hero.buff( Riding.class );
		if (now != null){
			now.detach();
			hero.spendAndNext( Actor.TICK );
			return;
		}
		TamingCapsule cap = TamingCapsule.get();
		if (cap == null) return;
		//가장 가까운 나와 있는 동료, 없으면 캡슐에서 가장 기운찬 동료
		Mob best = null;
		for (Mob m : TamerPartner.activePartners()){
			if (Dungeon.level.heroFOV[m.pos] && (best == null || Dungeon.level.distance( m.pos, hero.pos ) < Dungeon.level.distance( best.pos, hero.pos ))) best = m;
		}
		if (best == null){
			for (Mob m : cap.stored) if (cap.canSummon( m ) && (best == null || m.HP > best.HP)) best = m;
		} else {
			CellEmitter.get( best.pos ).burst( Speck.factory( Speck.DUST ), 5 );
			cap.stow( best );
		}
		if (best == null){
			GLog.w( Messages.get( this, "no_partner" ) );
			return;
		}
		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();
		Invisibility.dispel();

		Riding r = new Riding();
		r.uid = TamerPartner.bond( best ).uid;
		r.left = r.full = turns( hero );
		r.attachTo( hero );
		GLog.p( Messages.get( this, "mounted", best.name() ) );
		Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 0.8f, 1.2f );

		//짓밟기: 올라타는 기세로 둘레의 적을 밀쳐 냄
		int trample = hero.pointsInTalent( Talent.TRAMPLE );
		if (trample > 0){
			for (int n : PathFinder.NEIGHBOURS8){
				Char ch = Actor.findChar( hero.pos + n );
				if (ch == null || ch.alignment != Char.Alignment.ENEMY) continue;
				WandOfBlastWave.throwChar( ch, new Ballistica( ch.pos, ch.pos + n, Ballistica.MAGIC_BOLT ), trample, true, true, this );
			}
			PixelScene.shake( 2, 0.3f );
			Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.7f, 1.1f );
		}
		hero.spendAndNext( Actor.TICK );
	}

	@Override
	public int icon(){ return HeroIcon.BEAST_RIDE; }

	@Override
	public Talent[] talents(){
		return new Talent[]{ Talent.TRAMPLE, Talent.JOINT_FANG, Talent.LONG_RIDE, Talent.HEROIC_ENERGY };
	}

	// ── 다른 곳에서 부르는 갈고리

	//지금 타고 있는 동료 (없으면 null)
	public static Mob mount( Hero hero ){
		Riding r = hero == null ? null : hero.buff( Riding.class );
		return r == null ? null : r.mount();
	}

	public static float speedMultiplier( Hero hero ){
		return mount( hero ) == null ? 1f : SPEED;
	}

	//영웅이 받을 피해를 탈것이 먼저 받음. 돌려줌: 영웅에게 남는 피해
	public static int absorb( Hero hero, int dmg, Object src ){
		if (dmg <= 0 || src instanceof Hunger) return dmg;
		Riding r = hero.buff( Riding.class );
		Mob m = r == null ? null : r.mount();
		if (m == null) return dmg;
		int took = Math.min( dmg, m.HP );
		m.HP -= took;
		if (hero.sprite != null) hero.sprite.showStatus( CharSprite.WARNING, Messages.get( BeastRide.class, "took", took ) );
		if (m.HP <= 0){
			m.HP = 0;
			GLog.w( Messages.get( BeastRide.class, "fell", m.name() ) );
			r.detach();
		}
		return dmg - took;
	}

	//탈것이 문 피해
	public static class MountBite {}

	public static class Riding extends Buff {

		{
			type = buffType.POSITIVE;
			announced = true;
			actPriority = HERO_PRIO + 1;
		}

		private int uid = -1, left = 0, full = 1;
		private Saddle saddle;

		//나는 동료를 타고 있는지
		public boolean flies(){
			Mob m = mount();
			return m != null && m.flying && m.HP > 0;
		}

		public Mob mount(){
			TamingCapsule cap = TamingCapsule.get();
			if (cap == null) return null;
			for (Mob m : cap.stored){
				TamerPartner.Bond b = TamerPartner.bond( m );
				if (b != null && b.uid == uid) return m;
			}
			return null;
		}

		@Override
		public boolean attachTo( Char target ){
			if (super.attachTo( target )){
				Mob m = mount();
				if (m != null && m.flying) target.flying = true;
				return true;
			}
			return false;
		}

		@Override
		public boolean act(){
			Mob m = mount();
			if (m == null || m.HP <= 0 || --left <= 0){
				detach();
				return true;
			}
			if (m.flying) target.flying = true;
			bite( m );
			spend( TICK );
			return true;
		}

		//닿는 적 하나를 물어뜯음 (가장 체력이 적은 적)
		private void bite( final Mob m ){
			Char prey = null;
			for (int n : PathFinder.NEIGHBOURS8){
				Char ch = Actor.findChar( target.pos + n );
				if (ch == null || ch.alignment != Char.Alignment.ENEMY || !ch.isAlive() || ch.invisible > 0) continue;
				if (ch instanceof Mob && ((Mob) ch).state == ((Mob) ch).PASSIVE) continue;
				if (prey == null || ch.HP < prey.HP) prey = ch;
			}
			if (prey == null) return;
			m.pos = target.pos;
			if (saddle != null) saddle.bite( prey.pos );
			if (!Char.hit( m, prey, false )){
				if (prey.sprite != null) prey.sprite.showStatus( CharSprite.NEUTRAL, prey.defenseVerb() );
				return;
			}
			TamerPartner.Bond b = TamerPartner.bond( m );
			float dmg = m.damageRoll() * b.dmgMul() * (1f + 0.2f * ((Hero) target).pointsInTalent( Talent.JOINT_FANG ));
			prey.damage( Math.max( 0, Math.round( dmg ) - prey.drRoll() ), new MountBite() );
			if (prey.sprite != null) prey.sprite.flash();
			Wound.hit( prey.pos );
			Sample.INSTANCE.play( Assets.Sounds.HIT, 0.8f, 0.9f );
		}

		@Override
		public void detach(){
			Mob m = mount();
			Hero hero = (Hero) target;
			super.detach();
			if (m != null && m.flying && hero.buffs( Levitation.class ).isEmpty()){
				hero.flying = false;
				if (ShatteredPixelDungeon.scene() instanceof GameScene) Dungeon.level.occupyCell( hero );
			}
			//살아 있으면 곁에 내려 함께 싸움 (빈자리가 없거나 꺼내 둘 수가 차 있으면 캡슐에서 쉼)
			TamingCapsule cap = TamingCapsule.get();
			if (m == null || cap == null || m.HP <= 0 || !hero.isAlive() || !(ShatteredPixelDungeon.scene() instanceof GameScene)
					|| TamerPartner.activePartners().size() >= TamerPartner.maxOut()) return;
			for (int n : PathFinder.NEIGHBOURS8){
				int c = hero.pos + n;
				if (Dungeon.level.passable[c] && !Dungeon.level.avoid[c] && Actor.findChar( c ) == null){
					cap.setDown( m, c );
					return;
				}
			}
		}

		@Override
		public void fx( final boolean on ){
			if (!on){
				if (saddle != null) saddle.off();
				saddle = null;
				return;
			}
			//화면이 새로 만들어졌으면 예전 화면의 그림은 버림
			if (saddle != null && saddle.rider != target.sprite) saddle = null;
			//화면을 새로 만드는 중에는 아직 캐릭터 층이 없을 수 있어 다음 장면에서
			Game.runOnRenderThread( new Callback() {
				@Override
				public void call(){
					Mob m = mount();
					if (m == null || saddle != null || target == null || target.sprite == null || target.buff( Riding.class ) != Riding.this
							|| !(ShatteredPixelDungeon.scene() instanceof GameScene)) return;
					saddle = new Saddle( target.sprite, m );
				}
			} );
		}

		@Override
		public int icon(){ return BuffIndicator.MOMENTUM; }

		@Override
		public void tintIcon( Image icon ){ icon.hardlight( 1f, 0.7f, 0.3f ); }

		@Override
		public float iconFadePercent(){ return Math.max( 0, (full - left) / (float) full ); }

		@Override
		public String iconTextDisplay(){ return Integer.toString( left ); }

		@Override
		public String desc(){
			Mob m = mount();
			return Messages.get( this, "desc", m == null ? "" : m.name(), m == null ? 0 : m.HP, m == null ? 0 : m.HT, left );
		}

		private static final String UID = "uid", LEFT = "left", FULL = "full";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			bundle.put( UID, uid );
			bundle.put( LEFT, left );
			bundle.put( FULL, full );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			uid = bundle.getInt( UID );
			left = bundle.getInt( LEFT );
			full = Math.max( 1, bundle.getInt( FULL ) );
		}
	}

	//영웅을 살짝 들어 올리고, 그 아래에 동료의 그림을 붙여 함께 움직임
	private static class Saddle extends Gizmo {

		private final CharSprite rider, beast;

		Saddle( CharSprite rider, Mob mount ){
			this.rider = rider;
			mount.pos = rider.ch.pos;
			GameScene.addSprite( mount );
			beast = mount.sprite;
			rider.lift( Math.max( 5f, Math.min( 13f, beast.bodyHeight() * 0.6f ) ) );
			beast.carry( rider );
			rider.parent.add( this );
			GameScene.sortMobSprites();
		}

		void bite( int cell ){
			if (beast.parent != null && beast.ch != null){
				beast.ch.pos = rider.ch.pos;
				beast.attack( cell, new Callback() {
					@Override
					public void call(){}
				} );
			}
		}

		void off(){
			if (rider.parent != null) rider.lift( 0 );
			if (beast.ch != null && beast.ch.sprite == beast) beast.ch.sprite = null;
			if (beast.parent != null) beast.killAndErase();
			killAndErase();
		}

		@Override
		public void update(){
			super.update();
			if (rider.parent == null || beast.parent == null || !beast.exists){
				killAndErase();
				return;
			}
			if (beast.ch != null && rider.ch != null) beast.ch.pos = rider.ch.pos;
			beast.carry( rider );
		}
	}
}
