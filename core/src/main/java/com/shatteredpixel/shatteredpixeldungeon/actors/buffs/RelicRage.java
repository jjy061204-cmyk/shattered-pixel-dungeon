/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 유물수집가 갑옷 능력 '유물 폭주': 유물 하나가 강화 수치와 상관없이 제 힘을 한꺼번에 쏟아 냄 (12-30, 사용자 요청)
 *  폭주하는 유물은 이 버프가 들고 있음(가방·장비 칸에서 빠짐). 끝나면 파괴됨.
 *  도금한 유물(과 액체 황금)은 제자리에 잠든 채로 남고(Artifact.laySleep), 끝난 뒤 RelicCooling이 식히는 턴을 셈.
 *  새 유물을 넣으면 Kind에 한 줄 + begin·beat·onAttack 가운데 필요한 곳 + 문구(relicrage.<이름>·<이름>_desc)를 더할 것.
 *  힘은 유물이 아니라 영웅의 레벨로 셈. 영웅의 능력치를 바꾸는 것은 아래 static 메서드들을 Hero·Char에서 물어봄
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Challenges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.ConfusionGas;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.CorrosiveGas;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Electricity;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Freezing;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.ParalyticGas;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.ToxicGas;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.RelicPhantoms;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Chains;
import com.shatteredpixel.shatteredpixeldungeon.effects.Effects;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.effects.Pushing;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.BloodParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ElmoParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.FlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.LeafParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SnowParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SparkParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.Gold;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.AlchemistsToolkit;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.ChaliceOfBlood;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CloakOfShadows;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DemonContract;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.EtherealChains;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GuidingLantern;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.HornOfPlenty;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.LiquidGold;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.MasterThievesArmband;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.SandalsOfNature;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.SkeletonKey;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.TalismanOfForesight;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.TimekeepersHourglass;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.UnstableSpellbook;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.Collections;

public class RelicRage extends Buff {

	//유물마다 폭주하는 턴 (30~50, 셀수록 짧게)과 빛깔
	public enum Kind {
		TOOLKIT  ( AlchemistsToolkit.class,    40, 0x66D8FF ),
		CHALICE  ( ChaliceOfBlood.class,       40, 0xE03030 ),
		CLOAK    ( CloakOfShadows.class,       30, 0x8060C0 ),
		ROSE     ( DriedRose.class,            45, 0xE0F0FF ),
		CHAINS   ( EtherealChains.class,       40, 0x60B0FF ),
		HORN     ( HornOfPlenty.class,         40, 0xE0A050 ),
		ARMBAND  ( MasterThievesArmband.class, 50, 0xA0A0C0 ),
		SANDALS  ( SandalsOfNature.class,      50, 0x60D050 ),
		KEY      ( SkeletonKey.class,          45, 0xD0D0E0 ),
		TALISMAN ( TalismanOfForesight.class,  50, 0x50A8FF ),
		HOURGLASS( TimekeepersHourglass.class, 30, 0xFFD27F ),
		SPELLBOOK( UnstableSpellbook.class,    40, 0xB868FF ),
		LANTERN  ( GuidingLantern.class,       45, 0xFFF0A0 ),
		CONTRACT ( DemonContract.class,        40, 0xFF5028 ),
		GOLD     ( LiquidGold.class,           40, LiquidGold.COLOR ),
		OTHER    ( null,                       40, 0xFFFFFF );

		public final Class<? extends Artifact> relic;
		public final int turns, color;

		Kind( Class<? extends Artifact> relic, int turns, int color ){
			this.relic = relic;
			this.turns = turns;
			this.color = color;
		}

		public static Kind of( Artifact a ){
			for (Kind k : values()) if (k.relic != null && a != null && k.relic == a.getClass()) return k;
			return OTHER;
		}

		private String key(){ return name().toLowerCase( java.util.Locale.ENGLISH ); }

		public String title(){ return Messages.get( RelicRage.class, key() ); }

		public String desc( Hero hero ){
			int p = hero == null ? 1 : hero.lvl;
			String k = key() + "_desc";
			switch (this){
				case SANDALS:   return Messages.get( RelicRage.class, k, rootMin( p ), rootMax( p ) );
				case SPELLBOOK: return Messages.get( RelicRage.class, k, pageMin( p ), pageMax( p ) );
				case LANTERN:   return Messages.get( RelicRage.class, k, glareMin( p ), glareMax( p ) );
				case ROSE:      return Messages.get( RelicRage.class, k, RelicPhantoms.Remembered.health( p ), RelicPhantoms.Remembered.dmgMin( p ), RelicPhantoms.Remembered.dmgMax( p ) );
				default:        return Messages.get( RelicRage.class, k );
			}
		}
	}

	//영웅 레벨로 셈하는 피해
	private static int rootMin( int p ){ return 2 + p / 4; }
	private static int rootMax( int p ){ return 4 + p / 2; }
	private static int pageMin( int p ){ return 4 + p / 2; }
	private static int pageMax( int p ){ return 6 + 3 * p / 2; }
	private static int glareMin( int p ){ return 1 + p / 6; }
	private static int glareMax( int p ){ return 3 + p / 3; }

	public static final float SHARE = 0.5f, LEECH = 0.5f, SWALLOW = 0.35f;

	{
		type = buffType.POSITIVE;
		revivePersists = true;
	}

	private Artifact relic = null;
	private Kind kind = Kind.OTHER;
	private int left = 0, beat = 0, slot = -1;
	private boolean hidden = false;
	private ArrayList<Integer> robbed = new ArrayList<>();   //팔찌: 이미 턴 적

	private boolean kept = false;   //도금한 유물: 버프가 들고 있지 않고 제자리에 잠들어 있음 (Artifact.laySleep)

	public Artifact relic(){ return relic; }
	public Kind kind(){ return kind; }
	public boolean kept(){ return kept; }

	//제자리에 잠든 유물의 폭주가 끝나기까지 남은 턴
	public static int leftOf( Hero hero ){
		RelicRage r = hero == null ? null : hero.buff( RelicRage.class );
		return r != null && r.kept ? Math.max( 0, r.left ) : 0;
	}

	private static Artifact asleep( Hero hero ){
		if (hero != null) for (Item i : hero.belongings) if (i instanceof Artifact && ((Artifact) i).raging()) return (Artifact) i;
		return null;
	}

	public static boolean on( Char ch, Kind k ){
		if (!(ch instanceof Hero)) return false;
		RelicRage r = ch.buff( RelicRage.class );
		return r != null && r.kind == k;
	}

	// ───── 시작과 끝 ─────

	public static void start( Hero hero, Artifact a ){
		RelicRage r = new RelicRage();
		r.kind = Kind.of( a );
		r.left = r.kind.turns;
		r.slot = Dungeon.quickslot.getSlot( a );
		//제 힘을 못 이겨 저주도 함께 타 버림
		a.cursed = false;
		a.cursedKnown = true;
		a.beforeRage( hero );
		if (a.gilded() || a instanceof LiquidGold){
			r.kept = true;
			a.laySleep( hero, RelicCooling.turns( hero, r.kind.turns ) );
			RelicCooling.tend( hero );
		} else {
			if (a.isEquipped( hero )) a.doUnequip( hero, false, false );
			else a.detachAll( hero.belongings.backpack );
			Dungeon.quickslot.clearItem( a );
			r.relic = a;
		}
		r.attachTo( hero );
		r.begin( hero );
		Item.updateQuickslot();
	}

	private void begin( Hero hero ){
		if (kind == Kind.CHAINS) drag( hero );
		if (kind == Kind.ROSE) for (int i = 0; i < 3; i++) RelicPhantoms.Remembered.rise( hero, left );
		if (kind == Kind.CONTRACT) for (int i = 0; i < 3; i++) DemonContract.rampage( hero, left );
	}

	private void finish(){
		Hero hero = (Hero) target;
		Artifact a = relic, s = kept ? asleep( hero ) : null;
		relic = null;
		detach();
		com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.collector.RelicOverload.lastLight( hero, kind.color );
		if (s != null) GLog.w( Messages.get( RelicCooling.class, "started", s.name(), s.restLeft() ) );
		if (a == null) return;
		if (a.gilded() || a instanceof LiquidGold){
			//예전 저장: 버프가 들고 있던 도금한 유물
			RelicCooling.take( hero, a, RelicCooling.turns( hero, kind.turns ), slot );
		} else {
			GLog.n( Messages.get( this, "destroyed", a.name() ) );
			Sample.INSTANCE.play( Assets.Sounds.SHATTER );
			Sample.INSTANCE.play( Assets.Sounds.DEGRADE, 0.8f, 0.8f );
			if (hero.sprite != null) Splash.at( hero.sprite.center(), kind.color, 12 );
			com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.collector.RelicOverload.shards( hero );
		}
	}

	@Override
	public boolean attachTo( Char target ){
		if (!(target instanceof Hero) || !super.attachTo( target )) return false;
		if (kind == Kind.CLOAK && !hidden){
			hidden = true;
			target.invisible++;
		}
		immunities.clear();
		if (kind == Kind.TOOLKIT) Collections.addAll( immunities, ToxicGas.class, CorrosiveGas.class, ParalyticGas.class, ConfusionGas.class,
				Electricity.class, Freezing.class, Frost.class, Chill.class, Burning.class, Ooze.class, Corrosion.class, Poison.class );
		if (kind == Kind.LANTERN) Collections.addAll( immunities, Blindness.class );
		return true;
	}

	@Override
	public void detach(){
		if (hidden){
			hidden = false;
			if (target.invisible > 0) target.invisible--;
		}
		super.detach();
		if (Dungeon.level != null && (kind == Kind.ROSE || kind == Kind.CONTRACT)){
			for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
				if (m instanceof RelicPhantoms.Remembered) ((RelicPhantoms.Remembered) m).leave();
				else DemonContract.sendBack( m );
			}
		}
		if (kept && target instanceof Hero){
			kept = false;
			Artifact s = asleep( (Hero) target );
			if (s != null) s.endRage();   //이제부터 식음
		}
		//다른 까닭으로 버프가 풀려도 유물은 잃어버리지 않음
		if (relic != null && target instanceof Hero && target.isAlive()){
			Artifact a = relic;
			relic = null;
			RelicCooling.hand( (Hero) target, a, slot );
		}
	}

	// ───── 턴마다 ─────

	@Override
	public boolean act(){
		if (!target.isAlive() && target.HP <= 0){
			spend( TICK );
			return true;
		}
		if (--left < 0){
			finish();
			return true;
		}
		spend( TICK );
		if (kept) Item.updateQuickslot();
		beat++;
		if (Dungeon.level != null) pulse( (Hero) target );
		return true;
	}

	//보이는 적들 (가까운 순서)
	private static ArrayList<Mob> foes( final Hero hero, int reach ){
		ArrayList<Mob> out = new ArrayList<>();
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
			if (m.alignment == Char.Alignment.ENEMY && m.isAlive() && Dungeon.level.heroFOV[m.pos] && Dungeon.level.distance( hero.pos, m.pos ) <= reach) out.add( m );
		}
		Collections.sort( out, new java.util.Comparator<Mob>() {
			@Override
			public int compare( Mob a, Mob b ){
				return Dungeon.level.distance( hero.pos, a.pos ) - Dungeon.level.distance( hero.pos, b.pos );
			}
		} );
		return out;
	}

	private static boolean big( Char ch ){
		return Char.hasProp( ch, Char.Property.BOSS ) || Char.hasProp( ch, Char.Property.MINIBOSS );
	}

	private static void heal( Hero hero, int n ){
		n = Math.min( n, hero.HT - hero.HP );
		if (n <= 0) return;
		hero.HP += n;
		if (hero.sprite != null) hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( n ), FloatingText.HEALING );
	}

	private void pulse( Hero hero ){
		int p = hero.lvl;
		switch (kind){
			case TOOLKIT:   if (beat % 3 == 1) brew( hero ); break;
			case ROSE:      if (beat % 6 == 0 && RelicPhantoms.Remembered.standing() < 3) RelicPhantoms.Remembered.rise( hero, left ); break;
			case CONTRACT:  if (beat % 8 == 0 && DemonContract.rampaging() < 3) DemonContract.rampage( hero, left ); break;
			case CHAINS:    if (beat % 4 == 0) drag( hero ); break;
			case HORN:      gulp( hero ); break;
			case SANDALS:   thicket( hero, p ); break;
			case TALISMAN:  Buff.prolong( hero, MindVision.class, 2f ); break;
			case HOURGLASS:
				for (Mob m : foes( hero, 8 )) Buff.prolong( m, Slow.class, 2f );
				break;
			case SPELLBOOK: if (beat % 2 == 0) page( hero, p ); break;
			case LANTERN:
				for (Mob m : foes( hero, 4 )){
					m.damage( Random.NormalIntRange( glareMin( p ), glareMax( p ) ), this );
					if (m.isAlive()) Buff.prolong( m, Blindness.class, 2f );
					if (m.sprite != null) m.sprite.centerEmitter().burst( MagicMissile.WhiteParticle.YELLOW, 4 );
				}
				break;
			default: break;
		}
	}

	//연금술 도구 상자: 끓어넘친 약이 적에게 튐
	private void brew( Hero hero ){
		ArrayList<Mob> all = foes( hero, 8 );
		if (all.isEmpty()) return;
		int cell = Random.element( all ).pos;
		switch (Random.Int( 5 )){
			case 0: GameScene.add( Blob.seed( cell, 150, ToxicGas.class ) ); Splash.at( cell, 0x50FF60, 8 ); break;
			case 1:
				CorrosiveGas gas = Blob.seed( cell, 60, CorrosiveGas.class );
				gas.setStrength( 2 + hero.lvl / 5, getClass() );
				GameScene.add( gas );
				Splash.at( cell, 0xFF9040, 8 );
				break;
			case 2: GameScene.add( Blob.seed( cell, 60, ParalyticGas.class ) ); Splash.at( cell, 0xFFFF60, 8 ); break;
			case 3:
				for (int i : PathFinder.NEIGHBOURS9) if (!Dungeon.level.solid[cell + i]) GameScene.add( Blob.seed( cell + i, 6, Freezing.class ) );
				Splash.at( cell, 0x60C8FF, 8 );
				break;
			default:
				for (int i : PathFinder.NEIGHBOURS9) if (!Dungeon.level.solid[cell + i]) GameScene.add( Blob.seed( cell + i, 4, Electricity.class ) );
				Splash.at( cell, 0xFFFFC0, 8 );
				break;
		}
		Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.8f, 1.2f );
	}

	//에테르 사슬: 보이는 적을 모두 곁으로 끌어당김
	private void drag( Hero hero ){
		boolean any = false;
		for (Mob m : foes( hero, 8 )){
			if (Dungeon.level.adjacent( hero.pos, m.pos ) || Char.hasProp( m, Char.Property.IMMOVABLE )) continue;
			Ballistica path = new Ballistica( m.pos, hero.pos, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID );
			if (path.collisionPos != hero.pos) continue;
			int to = -1;
			for (int c : path.subPath( 1, path.dist )){
				if (c == hero.pos || Actor.findChar( c ) != null || Dungeon.level.solid[c] || Dungeon.level.pit[c]
						|| Char.hasProp( m, Char.Property.LARGE ) && !Dungeon.level.openSpace[c]) break;
				to = c;
			}
			if (to == -1) continue;
			int from = m.pos;
			m.pos = to;
			if (m.sprite != null && hero.sprite != null && hero.sprite.parent != null) GameScene.effectGizmo( new Chains( hero.sprite.center(), m.sprite.center(), Effects.Type.ETHEREAL_CHAIN, null ) );
			Actor.add( new Pushing( m, from, to ) );
			Dungeon.level.occupyCell( m );
			any = true;
		}
		if (any) Sample.INSTANCE.play( Assets.Sounds.CHAINS );
	}

	//풍요의 뿔: 약해진 적 하나를 저절로 삼킴
	private void gulp( Hero hero ){
		for (Mob m : foes( hero, 3 )){
			if (big( m ) || Char.hasProp( m, Char.Property.IMMOVABLE ) || m.HP > m.HT * SWALLOW) continue;
			HornOfPlenty.devour( hero, m );
			heal( hero, Math.max( 1, hero.HT / 10 ) );
			Hunger h = hero.buff( Hunger.class );
			if (h != null) h.satisfy( Hunger.STARVING / (Dungeon.isChallenged( Challenges.NO_FOOD ) ? 30f : 10f) );
			return;
		}
	}

	//자연의 신발: 둘레에 풀이 돋고, 뿌리가 적을 붙듦
	private void thicket( Hero hero, int p ){
		heal( hero, Math.max( 1, Math.round( hero.HT * 0.02f ) ) );
		boolean grew = false;
		for (int n = 0; n < 5; n++){
			int c = hero.pos + Random.IntRange( -2, 2 ) + Random.IntRange( -2, 2 ) * Dungeon.level.width();
			if (c < 0 || c >= Dungeon.level.length() || Dungeon.level.distance( hero.pos, c ) > 2) continue;
			int t = Dungeon.level.map[c];
			//키 큰 풀은 영웅의 시야를 막아 뿌리가 닿지 않게 되므로 낮은 풀만 돋음
			if ((t == Terrain.EMPTY || t == Terrain.EMPTY_DECO || t == Terrain.EMBERS)
					&& Dungeon.level.plants.get( c ) == null && Dungeon.level.traps.get( c ) == null && Dungeon.level.heroFOV[c]){
				Level.set( c, Terrain.GRASS );
				GameScene.updateMap( c );
				CellEmitter.get( c ).burst( LeafParticle.LEVEL_SPECIFIC, 3 );
				grew = true;
			}
		}
		if (beat % 3 == 0) for (Mob m : foes( hero, 3 )){
			m.damage( Random.NormalIntRange( rootMin( p ), rootMax( p ) ), this );
			if (m.isAlive()) Buff.prolong( m, Roots.class, 2f );
			CellEmitter.get( m.pos ).burst( LeafParticle.LEVEL_SPECIFIC, 6 );
			grew = true;
		}
		if (grew) Sample.INSTANCE.play( Assets.Sounds.PLANT, 0.5f, 1.2f );
	}

	//불안정한 마법서: 찢겨 나온 쪽의 주문이 저절로 터짐
	private void page( Hero hero, int p ){
		ArrayList<Mob> all = foes( hero, 8 );
		if (all.isEmpty()) return;
		Mob m = Random.element( all );
		int dmg = Random.NormalIntRange( pageMin( p ), pageMax( p ) );
		CellEmitter.get( hero.pos ).burst( ElmoParticle.FACTORY, 4 );
		switch (Random.Int( 5 )){
			case 0:
				CellEmitter.get( m.pos ).burst( FlameParticle.FACTORY, 10 );
				Sample.INSTANCE.play( Assets.Sounds.BURNING );
				m.damage( dmg, this );
				if (m.isAlive()) Buff.affect( m, Burning.class ).reignite( m, 4f );
				break;
			case 1:
				CellEmitter.get( m.pos ).burst( SnowParticle.FACTORY, 10 );
				Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.8f, 1.2f );
				m.damage( dmg, this );
				if (m.isAlive()) Buff.prolong( m, Chill.class, 5f );
				break;
			case 2:
				Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.8f );
				for (int i = 0; i < 3 && i < all.size(); i++){
					Mob q = all.get( i );
					q.sprite.centerEmitter().burst( SparkParticle.FACTORY, 6 );
					q.damage( Math.round( dmg * 0.7f ), this );
				}
				break;
			case 3:
				Sample.INSTANCE.play( Assets.Sounds.READ );
				for (Mob q : all) if (!big( q )){
					Terror t = Buff.affect( q, Terror.class, 4f );
					if (t != null) t.object = hero.id();
				}
				m.damage( dmg / 2, this );
				break;
			default:
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f, 1.2f );
				for (Mob q : all){
					q.damage( dmg / 2, this );
					if (q.isAlive()) Buff.prolong( q, Blindness.class, 3f );
				}
				break;
		}
	}

	// ───── 영웅 쪽에서 묻는 것 ─────

	private boolean sharing = false;

	//영웅의 물리 공격이 적중함 (Hero.attackProc)
	public static int onAttack( Hero hero, Char enemy, int damage ){
		RelicRage r = hero.buff( RelicRage.class );
		if (r == null || enemy == null || enemy == hero) return damage;
		switch (r.kind){
			case CHALICE:
				damage = Math.round( damage * (1f + 0.5f * (1f - hero.HP / (float) hero.HT)) );
				int drink = Math.round( Math.min( damage, enemy.HP ) * LEECH );
				if (drink > 0 && hero.HP < hero.HT){
					heal( hero, drink );
					if (enemy.sprite != null) enemy.sprite.emitter().burst( BloodParticle.BURST, 6 );
				}
				break;
			case CHAINS:
				if (!r.sharing && damage > 0){
					r.sharing = true;
					try {
						for (Mob m : foes( hero, 8 )) if (m != enemy){
							if (m.sprite != null && enemy.sprite != null) GameScene.effectGizmo( new Chains( enemy.sprite.center(), m.sprite.center(), Effects.Type.ETHEREAL_CHAIN, null ) );
							m.damage( Math.max( 1, Math.round( damage * SHARE ) ), r );
						}
					} finally { r.sharing = false; }
				}
				break;
			case ARMBAND:
				if (enemy instanceof Mob && enemy.alignment == Char.Alignment.ENEMY) r.rob( hero, (Mob) enemy );
				break;
			case KEY:
				damage = Math.round( damage * 1.25f );
				if (enemy.alignment == Char.Alignment.ENEMY) Buff.prolong( enemy, Roots.class, big( enemy ) ? 1f : 2f );
				break;
			case GOLD:
				damage = Math.round( damage * 1.25f );
				if (enemy.alignment == Char.Alignment.ENEMY) r.touch( hero, enemy, damage );
				break;
			case OTHER:
				damage = Math.round( damage * 1.4f );
				break;
			default: break;
		}
		return damage;
	}

	//대도의 팔찌: 적마다 한 번 전리품을 빼앗고, 때릴 때마다 힘과 금화를 훔침
	private void rob( Hero hero, Mob m ){
		Buff.prolong( m, Weakness.class, 3f );
		int n = 3 + Dungeon.scalingDepth() / 2;
		Dungeon.level.drop( new Gold( n ), hero.pos ).sprite.drop( m.pos );
		if (robbed.contains( m.id() ) || big( m )) return;
		robbed.add( m.id() );
		MasterThievesArmband.rob( hero, m );
	}

	//액체 황금: 때린 적이 금으로 굳고, 쓰러뜨린 적은 금화가 됨
	private void touch( Hero hero, Char enemy, int damage ){
		if (enemy.HP <= damage){
			Dungeon.level.drop( new Gold( 8 + 2 * Dungeon.scalingDepth() ), enemy.pos ).sprite.drop();
			CellEmitter.center( enemy.pos ).burst( Speck.factory( Speck.COIN ), 8 );
		} else if (Random.Int( 10 ) < 3){
			if (big( enemy )) Buff.prolong( enemy, Cripple.class, 3f );
			else Buff.prolong( enemy, Paralysis.class, 3f );
			if (enemy.sprite != null) enemy.sprite.centerEmitter().burst( MagicMissile.WhiteParticle.YELLOW, 12 );
			Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 0.8f );
		}
	}

	//Hero.damage
	public static int onDamaged( Hero hero, int dmg ){
		return dmg > 0 && on( hero, Kind.OTHER ) ? Math.max( 1, Math.round( dmg * 0.75f ) ) : dmg;
	}

	//Char.spend
	public static float haste( Hero hero ){
		RelicRage r = hero.buff( RelicRage.class );
		return r == null ? 1f : r.kind == Kind.HOURGLASS ? 2f : r.kind == Kind.GOLD ? 1.25f : 1f;
	}

	//Char.attack: 해골 열쇠가 폭주하면 방어력이 소용없음
	public static boolean pierces( Char attacker ){ return on( attacker, Kind.KEY ); }

	//Char.rollHit
	public static boolean sure( Char attacker ){ return on( attacker, Kind.TALISMAN ); }
	public static float evasion( Char defender ){ return on( defender, Kind.TALISMAN ) ? 4f : 1f; }

	// ───── 표시 ─────

	@Override public int icon(){ return BuffIndicator.RELIC_RAGE; }
	@Override public void tintIcon( Image icon ){ icon.hardlight( kind.color ); }
	@Override public float iconFadePercent(){ return Math.max( 0, (kind.turns - left) / (float) kind.turns ); }
	@Override public String iconTextDisplay(){ return Integer.toString( Math.max( 0, left ) ); }
	@Override public String name(){ return kind.title(); }

	@Override
	public String desc(){
		String s = kind.desc( target instanceof Hero ? (Hero) target : Dungeon.hero );
		Artifact a = kept ? asleep( Dungeon.hero ) : relic;
		if (a != null) s += "\n\n" + Messages.get( this, a.gilded() || a instanceof LiquidGold ? "after_gilded" : "after", a.name() );
		return s + "\n\n" + Messages.get( this, "left", Math.max( 0, left ) );
	}

	@Override
	public void fx( boolean on ){
		if (on) target.sprite.aura( kind.color, 6 );
		else target.sprite.clearAura();
	}

	private static final String RELIC = "relic", KIND = "kind", LEFT = "left", BEAT = "beat", SLOT = "slot", ROBBED = "robbed", KEPT = "kept";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		if (relic != null) bundle.put( RELIC, relic );
		bundle.put( KIND, kind );
		bundle.put( LEFT, left );
		bundle.put( BEAT, beat );
		bundle.put( SLOT, slot );
		bundle.put( KEPT, kept );
		int[] r = new int[robbed.size()];
		for (int i = 0; i < r.length; i++) r[i] = robbed.get( i );
		bundle.put( ROBBED, r );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		relic = bundle.contains( RELIC ) ? (Artifact) bundle.get( RELIC ) : null;
		kind = bundle.getEnum( KIND, Kind.class );
		left = bundle.getInt( LEFT );
		beat = bundle.getInt( BEAT );
		slot = bundle.getInt( SLOT );
		kept = bundle.getBoolean( KEPT );
		robbed.clear();
		int[] r = bundle.getIntArray( ROBBED );
		if (r != null) for (int i : r) robbed.add( i );
	}
}
