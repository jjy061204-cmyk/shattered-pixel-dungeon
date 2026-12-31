/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 기사단장 갑옷 능력 2: 오의 (12-29, 사용자 요청 — 검술마다 다른 필살기)
 *   북부 군기 돌격 · 남부 천 자루의 바늘 · 동방 무월참 · 왕실 왕의 심판 · 서부 쌍룡 회천 · 변경 산 무너뜨리기
 *  모든 타격은 무기 공격(반드시 적중)이라 마법부여와 무기의 효과가 그대로 실림
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.knight;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Posture;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Swordsmanship;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.KnightTalents;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordStyle;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Pushing;
import com.shatteredpixel.shatteredpixeldungeon.effects.SaintFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.SwordStyleFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.TwinDragons;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.ConeAOE;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.tweeners.Delayer;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class SecretArt extends ArmorAbility {

	{
		baseChargeUse = 50f;
	}

	public static final float CHARGE = 1.8f, NEEDLE = 0.5f, MOONLESS = 1.3f, JUDGE = 1.6f, GRUDGE = 0.3f, WHEEL = 0.6f, FALL = 1.9f, FALL_FAR = 0.9f, HEAVEN = 2.2f, HEAVEN_SIDE = 1.5f;
	public static final int CHARGE_RANGE = 5, NEEDLES = 9, NEEDLE_RANGE = 5, MOON_RANGE = 4, JUDGE_RANGE = 3, WHEEL_TURNS = 5, WHEEL_RANGE = 2, FALL_RANGE = 5, HEAVEN_RANGE = 7;

	private static SwordStyle style(){ return SwordStyle.of( Dungeon.hero ); }

	//앞을 고르는 오의만
	private static boolean picks( SwordStyle s ){ return s == SwordStyle.NORTH || s == SwordStyle.EAST || s == SwordStyle.HEAVY || s == SwordStyle.SAINT; }

	@Override
	public String targetingPrompt(){ return picks( style() ) ? Messages.get( this, "prompt", title( style() ) ) : null; }

	@Override
	public int targetedPos( Char user, int dst ){ return dst; }

	public static String title( SwordStyle s ){ return Messages.get( SecretArt.class, s.name().toLowerCase( java.util.Locale.ENGLISH ) ); }

	private static float power( Hero hero ){ return 1f + 0.1f * hero.pointsInTalent( Talent.HIDDEN_LORE ); }

	// ───── 펼치기 ─────

	@Override
	protected void activate( ClassArmor armor, final Hero hero, Integer target ) {
		Swordsmanship s = Swordsmanship.of( hero );
		if (s == null || target == null || !hero.ready) return;
		SwordStyle st = s.style();
		if (picks( st ) && target == hero.pos) return;
		//앞에 쓴 능력(오러 블레이드 따위)의 몸짓이 남아 있으면, 그 몸짓이 끝나며 오의가 끝나기 전에 조작이 돌아옴 (12-31)
		hero.sprite.idle();
		boolean done;
		Strike k = new Strike( hero, s, armor );
		switch (st){
			case NORTH: default: done = march( k, target ); break;
			case SOUTH: done = needles( k ); break;
			case EAST:  done = moonless( k, target ); break;
			case ROYAL: done = judge( k ); break;
			case TWIN:  done = wheel( k ); break;
			case HEAVY: done = fall( k, target ); break;
			case SAINT: done = heaven( k, target ); break;
		}
		if (!done) return;
		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();
		Invisibility.dispel();
		GLog.p( Messages.get( this, "shout", title( st ) ) );
		hero.sprite.showStatus( st.color, title( st ) );
	}

	//오의 한 번 동안의 셈
	private static class Strike {
		final Hero hero;
		final Swordsmanship s;
		final ClassArmor armor;
		int kills = 0;

		Strike( Hero hero, Swordsmanship s, ClassArmor armor ){
			this.hero = hero;
			this.s = s;
			this.armor = armor;
		}

		boolean hit( Char e, float mult ){
			if (e == null || !e.isAlive() || !hero.isAlive() || !Char.foeTarget( e )) return false;
			s.art = true;
			boolean hit = hero.attack( e, mult * power( hero ), 0, Char.INFINITE_ACCURACY );
			s.art = false;
			if (hit) KnightTalents.onArtHit( hero, e );
			if (!e.isAlive()) kills++;
			return hit;
		}

		void end(){
			reward( hero, s, armor, kills );
			Dungeon.observe();
			GameScene.updateFog();
			if (hero.isAlive()) hero.spendAndNext( Actor.TICK );
		}
	}

	//여세: 기세 1/2/3/4를 얻음. 결정타: 오의로 처치할 때마다 충전 4/8/12/16%를 돌려받음 (한 번에 32%까지)
	private static void reward( Hero hero, Swordsmanship s, ClassArmor armor, int kills ){
		int m = hero.pointsInTalent( Talent.LASTING_MOMENTUM ), f = hero.pointsInTalent( Talent.FINISHING_ART );
		if (m > 0) s.gainMomentum( m );
		if (f > 0 && kills > 0){
			armor.charge = Math.min( 100, armor.charge + Math.min( 32, 4 * f * kills ) );
			armor.updateQuickslot();
		}
	}

	private static ArrayList<Char> foes( Hero hero, int center, int range ){
		ArrayList<Char> out = new ArrayList<>();
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
			if (Char.foeTarget( m ) && Dungeon.level.heroFOV[m.pos] && Dungeon.level.distance( center, m.pos ) <= range && !hero.isCharmedBy( m )) out.add( m );
		}
		return out;
	}

	private static boolean stand( int c ){
		return Dungeon.level.insideMap( c ) && Dungeon.level.passable[c] && !Dungeon.level.avoid[c] && Actor.findChar( c ) == null;
	}

	private static boolean warn( String key ){
		GLog.w( Messages.get( SecretArt.class, key ) );
		return false;
	}

	//북부 군기 돌격: 곧은 길을 다섯 칸까지 뚫고 지나가며 길과 그 양옆의 적을 모두 벰
	private boolean march( final Strike k, int target ){
		final Hero hero = k.hero;
		if (hero.rooted) return warn( "rooted" );
		Ballistica b = new Ballistica( hero.pos, target, Ballistica.STOP_SOLID );
		int land = -1;
		ArrayList<Integer> lane = new ArrayList<>();
		for (int i = 1; i <= Math.min( CHARGE_RANGE, b.dist ); i++) if (stand( b.path.get( i ) )) land = i;
		if (land == -1) return warn( "no_room" );
		for (int i = 1; i <= land; i++) lane.add( b.path.get( i ) );
		final ArrayList<Char> cut = new ArrayList<>();
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
			if (!Char.foeTarget( m )) continue;
			for (int c : lane) if (Dungeon.level.distance( c, m.pos ) <= 1){
				cut.add( m );
				break;
			}
		}
		final int to = b.path.get( land );
		final PointF from = hero.sprite.center();
		hero.busy();
		Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 0.8f, 1.1f );
		SwordStyleFX.march( hero, lane );
		hero.sprite.jump( hero.pos, to, 0, 0.1f + 0.04f * land, new Callback() {
			@Override
			public void call() {
				hero.move( to, false );
				Dungeon.level.occupyCell( hero );
				PixelScene.shake( 1, 0.3f );
				for (Char e : cut){
					if (e.sprite != null) SwordStyleFX.cut( e.sprite, SwordStyle.NORTH, from );
					k.hit( e, CHARGE );
				}
				k.end();
			}
		} );
		return true;
	}

	//남부 천 자루의 바늘: 다섯 칸 안의 적들 사이를 오가며 아홉 번 벰
	private boolean needles( final Strike k ){
		if (foes( k.hero, k.hero.pos, NEEDLE_RANGE ).isEmpty()) return warn( "no_foe" );
		k.hero.busy();
		k.hero.sprite.alpha( 0.3f );
		needle( k, 0 );
		return true;
	}

	private void needle( final Strike k, final int n ){
		final Hero hero = k.hero;
		ArrayList<Char> near = foes( hero, hero.pos, NEEDLE_RANGE );
		if (n >= NEEDLES || near.isEmpty() || !hero.isAlive()){
			hero.sprite.alpha( 1f );
			hero.sprite.idle();
			k.end();
			return;
		}
		final Char e = Random.element( near );
		SwordStyleFX.needle( hero, e.sprite, n );
		k.hit( e, NEEDLE );
		hero.sprite.parent.add( new Delayer( 0.11f ){
			@Override
			protected void onComplete(){
				super.onComplete();
				needle( k, n + 1 );
			}
		} );
	}

	//동방 무월참: 거합을 끝까지 끌어올려 앞 네 칸의 부채꼴을 통째로 가름
	private boolean moonless( final Strike k, int target ){
		final Hero hero = k.hero;
		ConeAOE cone = new ConeAOE( new Ballistica( hero.pos, target, Ballistica.WONT_STOP ), MOON_RANGE, 120, Ballistica.STOP_SOLID );
		final ArrayList<Char> cut = new ArrayList<>();
		for (int c : cone.cells){
			Char e = Actor.findChar( c );
			if (e != null && e != hero && Char.foeTarget( e ) && !cut.contains( e )) cut.add( e );
		}
		if (cut.isEmpty()) return warn( "no_foe" );
		final int aim = target;
		hero.busy();
		hero.sprite.idle();   //앞 턴의 몸짓(마시기 따위)이 남아 있다가 끝나면 차례를 넘겨 버리므로 치워 둠
		hero.sprite.turnTo( hero.pos, aim );
		SwordStyleFX.moonless( hero, aim, cone.cells, cut );
		//달이 사라지는 순간
		hero.sprite.parent.add( new Delayer( SwordStyleFX.MOONLESS ){
			@Override
			protected void onComplete(){
				super.onComplete();
				Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.6f );
			}
		} );
		hero.sprite.parent.add( new Delayer( SwordStyleFX.MOON_CUT ){
			@Override
			protected void onComplete(){
				super.onComplete();
				for (Char e : cut){
					k.s.setIai( k.s.iaiCap() );
					k.hit( e, MOONLESS );
				}
				k.s.settleIai( hero );
				hero.sprite.idle();
				k.end();
			}
		} );
		return true;
	}

	//왕실 왕의 심판: 세 칸 안의 적을 곁으로 끌어모은 뒤 금빛 검을 내림. 되받아친 만큼(응징) 강해지고 방어막을 얻음
	private boolean judge( final Strike k ){
		final Hero hero = k.hero;
		final ArrayList<Char> all = foes( hero, hero.pos, JUDGE_RANGE );
		if (all.isEmpty()) return warn( "no_foe" );
		hero.busy();
		hero.sprite.gesture( hero.pos );
		for (Char e : all){
			if (Dungeon.level.adjacent( hero.pos, e.pos ) || Char.hasProp( e, Char.Property.IMMOVABLE )) continue;
			int best = -1;
			for (int i : PathFinder.NEIGHBOURS8){
				int c = hero.pos + i;
				if (!stand( c ) || Char.hasProp( e, Char.Property.LARGE ) && !Dungeon.level.openSpace[c]) continue;
				if (best == -1 || Dungeon.level.trueDistance( c, e.pos ) < Dungeon.level.trueDistance( best, e.pos )) best = c;
			}
			if (best == -1 || new Ballistica( e.pos, best, Ballistica.PROJECTILE | Ballistica.IGNORE_SOFT_SOLID ).collisionPos != best) continue;
			int old = e.pos;
			e.pos = best;
			Actor.add( new Pushing( e, old, best ) );
			Dungeon.level.occupyCell( e );
		}
		int n = 8 + hero.lvl;
		Buff.affect( hero, Barrier.class ).incShield( n );
		hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( n ), FloatingText.SHIELDING );
		SwordStyleFX.oath( hero.sprite );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 0.8f );
		final float mult = JUDGE + GRUDGE * k.s.takeGrudge();
		hero.sprite.parent.add( new Delayer( 0.35f ){
			@Override
			protected void onComplete(){
				super.onComplete();
				ArrayList<CharSprite> marks = new ArrayList<>();
				for (Char e : all) if (e.isAlive() && e.sprite != null && Dungeon.level.distance( hero.pos, e.pos ) <= JUDGE_RANGE) marks.add( e.sprite );
				SwordStyleFX.judge( marks );
				hero.sprite.parent.add( new Delayer( 0.16f ){
					@Override
					protected void onComplete(){
						super.onComplete();
						Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 1f, 0.7f );
						PixelScene.shake( 2, 0.4f );
						for (Char e : all) if (Dungeon.level.distance( hero.pos, e.pos ) <= JUDGE_RANGE) k.hit( e, mult );
						k.end();
					}
				} );
			}
		} );
		return true;
	}

	//서부 쌍룡 회천: 두 무기가 다섯 턴 동안 몸 둘레를 돌며 두 칸 안의 적을 벰
	private boolean wheel( Strike k ){
		Buff.affect( k.hero, Wheel.class ).start( power( k.hero ) );
		k.hero.sprite.operate( k.hero.pos );
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.7f );
		k.end();
		return true;
	}

	//변경 산 무너뜨리기: 다섯 칸 안으로 뛰어올라 내리찍음. 곁은 자세가 바로 무너지고, 그 바깥은 한 칸 흔들림
	private boolean fall( final Strike k, int target ){
		final Hero hero = k.hero;
		if (hero.rooted) return warn( "rooted" );
		if (Dungeon.level.distance( hero.pos, target ) > FALL_RANGE || !Dungeon.level.heroFOV[target]) return warn( "too_far" );
		int land = stand( target ) ? target : -1;
		if (land == -1) for (int i : PathFinder.NEIGHBOURS8){
			int c = target + i;
			if ((stand( c ) || c == hero.pos) && (land == -1 || Dungeon.level.trueDistance( hero.pos, c ) < Dungeon.level.trueDistance( hero.pos, land ))) land = c;
		}
		if (land == -1) return warn( "no_room" );
		final int to = land;
		hero.busy();
		hero.sprite.jump( hero.pos, to, 28, 0.42f, new Callback() {
			@Override
			public void call() {
				if (to != hero.pos) hero.move( to, false );
				Dungeon.level.occupyCell( hero );
				SwordStyleFX.slam( hero );
				PixelScene.shake( 4, 0.6f );
				Sample.INSTANCE.play( Assets.Sounds.ROCKS, 1f, 0.8f );
				Sample.INSTANCE.play( Assets.Sounds.HIT_CRUSH, 1f, 0.7f );
				for (Char e : foes( hero, to, 2 )){
					boolean near = Dungeon.level.adjacent( to, e.pos );
					if (near && k.hit( e, FALL )) Posture.shake( hero, e, Posture.FULL );
					else if (!near) k.hit( e, FALL_FAR );
				}
				k.end();
			}
		} );
		return true;
	}

	//검성 일검개천: 하늘까지 닿는 빛의 검을 내리그어 앞으로 곧게 갈라 버림. 가운데 줄은 크게, 그 양옆은 조금 덜
	private boolean heaven( final Strike k, int target ){
		final Hero hero = k.hero;
		Ballistica b = new Ballistica( hero.pos, target, Ballistica.WONT_STOP );
		final ArrayList<Integer> lane = new ArrayList<>();
		for (int i = 1; i < b.path.size() && i <= HEAVEN_RANGE && !Dungeon.level.solid[b.path.get( i )]; i++) lane.add( b.path.get( i ) );
		if (lane.isEmpty()) return warn( "no_room" );
		//가운데 줄의 칸마다 가장 가까운 칸을 적어 둠 (그 칸이 갈라질 때 함께 맞음)
		final ArrayList<Char> cut = new ArrayList<>();
		final ArrayList<Integer> when = new ArrayList<>();
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
			if (!Char.foeTarget( m ) || hero.isCharmedBy( m )) continue;
			int best = -1;
			for (int i = 0; i < lane.size(); i++) if (Dungeon.level.distance( lane.get( i ), m.pos ) <= 1
					&& (best == -1 || Dungeon.level.trueDistance( lane.get( i ), m.pos ) < Dungeon.level.trueDistance( lane.get( best ), m.pos ))) best = i;
			if (best == -1) continue;
			cut.add( m );
			when.add( best );
		}
		hero.busy();
		hero.sprite.turnTo( hero.pos, target );
		hero.sprite.gesture( hero.pos );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 0.7f );
		SaintFX.heaven( hero, lane );
		hero.sprite.parent.add( new Delayer( SaintFX.HEAVEN ){
			@Override
			protected void onComplete(){
				super.onComplete();
				hero.sprite.swing( lane.get( 0 ) );
				PixelScene.shake( 5, 0.7f );
				Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 0.6f );
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f, 1.2f );
			}
		} );
		for (int i = 0; i < lane.size(); i++){
			final int step = i;
			hero.sprite.parent.add( new Delayer( SaintFX.HEAVEN + SaintFX.PILLAR * (i + 1) ){
				@Override
				protected void onComplete(){
					super.onComplete();
					for (int n = 0; n < cut.size(); n++) if (when.get( n ) == step) k.hit( cut.get( n ), lane.contains( cut.get( n ).pos ) ? HEAVEN : HEAVEN_SIDE );
					if (step < lane.size() - 1) return;
					hero.sprite.idle();
					k.end();
				}
			} );
		}
		return true;
	}

	@Override public int icon(){ return HeroIcon.SECRET_ART; }

	@Override
	public Talent[] talents() {
		return new Talent[]{ Talent.HIDDEN_LORE, Talent.LASTING_MOMENTUM, Talent.FINISHING_ART, Talent.HEROIC_ENERGY };
	}

	//지금 익힌 검술의 오의를 맨 앞에
	@Override
	public String desc(){
		String d = super.desc();
		if (Swordsmanship.of( Dungeon.hero ) == null) return d;
		return "_" + title( style() ) + "_\n" + detail( Dungeon.hero, style() ) + "\n\n" + d;
	}

	public static String detail( Hero hero, SwordStyle s ){
		float p = power( hero ) * 100;
		String key = s.name().toLowerCase( java.util.Locale.ENGLISH ) + "_desc";
		switch (s){
			case NORTH: default: return Messages.get( SecretArt.class, key, CHARGE_RANGE, Math.round( CHARGE * p ) );
			case SOUTH: return Messages.get( SecretArt.class, key, NEEDLE_RANGE, NEEDLES, Math.round( NEEDLE * p ) );
			case EAST:  return Messages.get( SecretArt.class, key, MOON_RANGE, Math.round( MOONLESS * p ) );
			case ROYAL: return Messages.get( SecretArt.class, key, JUDGE_RANGE, Math.round( JUDGE * p ), Math.round( GRUDGE * p ), 8 + hero.lvl );
			case TWIN:  return Messages.get( SecretArt.class, key, WHEEL_TURNS, WHEEL_RANGE, Math.round( WHEEL * p ) );
			case SAINT: return Messages.get( SecretArt.class, key, HEAVEN_RANGE, Math.round( HEAVEN * p ), Math.round( HEAVEN_SIDE * p ) );
			case HEAVY: return Messages.get( SecretArt.class, key, FALL_RANGE, Math.round( FALL * p ), Math.round( FALL_FAR * p ) );
		}
	}

	//쌍룡 회천: 몸 둘레를 도는 두 무기
	public static class Wheel extends Buff {

		{ type = buffType.POSITIVE; }

		private int left = 0;
		private float power = 1f;
		private boolean hand = false;
		private TwinDragons dragons = null;

		void start( float power ){
			left = WHEEL_TURNS;
			this.power = power;
			fx( true );
		}

		@Override
		public boolean act() {
			fx( true );
			Hero hero = (Hero) target;
			Swordsmanship s = Swordsmanship.of( hero );
			if (left <= 0 || s == null || !hero.isAlive()){
				detach();
				return true;
			}
			left--;
			hand = !hand;
			if (dragons != null) dragons.lash();
			for (Char e : foes( hero, hero.pos, WHEEL_RANGE )){
				if (!hero.isAlive()) break;
				hero.belongings.offhand = hand;
				s.art = true;
				SwordStyleFX.fang( e.sprite );
				if (hero.attack( e, WHEEL * power, 0, Char.INFINITE_ACCURACY )) KnightTalents.onArtHit( hero, e );
				s.art = false;
			}
			s.syncHand();
			if (left <= 0) detach();
			else spend( TICK );
			return true;
		}

		@Override
		public void fx( boolean on ) {
			if (on){
				if (target == null || target.sprite == null || target.sprite.parent == null || dragons != null && dragons.parent != null) return;
				dragons = TwinDragons.rise( (Hero) target );
			} else if (dragons != null){
				dragons.stop();
				dragons = null;
			}
		}

		@Override public int icon(){ return BuffIndicator.MOMENTUM; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( SwordStyle.TWIN.color ); }
		@Override public String iconTextDisplay(){ return Integer.toString( left ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (WHEEL_TURNS - left) / (float) WHEEL_TURNS ); }
		@Override public String name(){ return title( SwordStyle.TWIN ); }
		@Override public String desc(){ return Messages.get( this, "desc", WHEEL_RANGE, Math.round( 100 * WHEEL * power ), left ); }

		@Override
		public void storeInBundle( Bundle b ){
			super.storeInBundle( b );
			b.put( "left", left ); b.put( "power", power ); b.put( "hand", hand );
		}

		@Override
		public void restoreFromBundle( Bundle b ){
			super.restoreFromBundle( b );
			left = b.getInt( "left" ); power = b.getFloat( "power" ); hand = b.getBoolean( "hand" );
		}
	}
}
