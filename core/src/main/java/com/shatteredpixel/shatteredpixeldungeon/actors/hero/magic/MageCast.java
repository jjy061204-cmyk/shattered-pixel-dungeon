/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 마도사의 마법을 실제로 쓰는 곳 (12-25): 조준 → 마나 → 효과. 자기 마법에는 자신과 아군이 다치지 않음
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Frost;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Haste;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Levitation;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MagicImmune;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Mana;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ManaArmor;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.MagusTalents;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.Lifeline;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.BlobEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.BlastParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.EarthParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.FlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SnowParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SparkParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTeleportation;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.ConeAOE;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.CellSelector;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.QuickSlotButton;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.HashSet;

public class MageCast {

	//피해의 근원: 마법 피해 (AntiMagic.RESISTS에 들어 있음) / 강철학파는 물리 피해
	public static class SpellDamage {}
	public static class SteelDamage {}
	private static final SpellDamage MAGIC = new SpellDamage();
	private static final SteelDamage STEEL = new SteelDamage();

	public static final float WIND_WALK_TURNS = 6f;

	public static int blinkCooldown( Hero hero ){ return 6 - MagusTalents.blinkHaste( hero ); }
	public static int stoneArmor( int lvl ){ return 10 + 3 * lvl; }

	// ─────────────────────────────── 쓰기 전에

	//쓸 수 없으면 까닭을 알려 줌
	private static String blocked( Hero hero, MageSpell s ){
		ArcaneTome tome = ArcaneTome.equipped( hero );
		if (tome == null) return "need_tome";
		if (hero.buff( MagicImmune.class ) != null) return "no_magic";
		if (!s.owned( hero ) || !s.learned( hero )) return "not_learned";
		Mana m = Mana.of( hero );
		if (m == null || m.current() < s.cost( hero )) return "no_mana";
		if (s == MageSpell.BLINK && m.blinkCd > 0) return "blink_wait";
		if (s == MageSpell.BLINK && hero.rooted) return "rooted";
		if (s == MageSpell.FLASH_STEP && hero.rooted) return "rooted";
		return null;
	}

	public static boolean canUse( Hero hero, MageSpell s ){
		return blocked( hero, s ) == null;
	}

	//조준한 채 버튼을 한 번 더 누르면 그 적에게 바로 씀 (원작의 자동 조준처럼)
	private static MageSpell aiming = null;
	private static Char aimTarget = null;

	private static void endAim(){
		aiming = null;
		aimTarget = null;
		MageFX.unmark();
	}

	public static void use( final Hero hero, final MageSpell s ){
		if (hero == null || !hero.ready) return;
		if (aiming == s && aimTarget != null && aimTarget.isAlive() && Dungeon.level.heroFOV[aimTarget.pos]){
			GameScene.handleCell( aimTarget.pos );
			return;
		}
		String why = blocked( hero, s );
		if (why != null){
			Mana m = Mana.of( hero );
			if (why.equals( "blink_wait" )) GLog.w( Messages.get( MageCast.class, why, m.blinkCd ) );
			else GLog.w( Messages.get( MageCast.class, why ) );
			return;
		}
		if (s.aim == MageSpell.Aim.SELF){
			begin( hero, s, hero.pos );
			return;
		}
		Char suggest = s.aim == MageSpell.Aim.EMPTY ? null : nearest( hero, s );
		GameScene.selectCell( new CellSelector.Listener() {
			@Override
			public void onSelect( Integer cell ){
				endAim();
				if (cell == null) return;
				if (blocked( hero, s ) != null) return;
				int at = resolve( hero, s, cell );
				if (at >= 0) begin( hero, s, at );
			}
			@Override
			public String prompt(){
				return Messages.get( MageCast.class, "prompt", s.title() );
			}
		} );
		if (suggest != null){
			aiming = s;
			aimTarget = suggest;
			QuickSlotButton.target( suggest );
			MageFX.mark( suggest.sprite );
		}
	}

	private static Char nearest( Hero hero, MageSpell s ){
		int range = s.range( hero );
		Char last = QuickSlotButton.lastTarget;
		if (foe( last ) && Dungeon.level.distance( hero.pos, last.pos ) <= range && Dungeon.level.heroFOV[last.pos]) return last;
		Char best = null;
		for (Mob m : Dungeon.level.mobs){
			if (!foe( m ) || Char.hasProp( m, Char.Property.OBJECT ) || !Dungeon.level.heroFOV[m.pos] || Dungeon.level.distance( hero.pos, m.pos ) > range) continue;
			if (best == null || Dungeon.level.distance( hero.pos, m.pos ) < Dungeon.level.distance( hero.pos, best.pos )) best = m;
		}
		return best;
	}

	public static boolean foe( Char ch ){
		return ch != null && ch != Dungeon.hero && ch.isAlive() && Char.foeTarget( ch ) && ch.alignment != Char.Alignment.ALLY;
	}

	//고른 칸을 마법에 맞게. 쓸 수 없으면 -1
	private static int resolve( Hero hero, MageSpell s, int cell ){
		int range = s.range( hero );
		switch (s.aim){
			case BOLT: case CONE:
				if (cell == hero.pos) return -1;
				return cell;
			case ENEMY: {
				Char ch = Actor.findChar( cell );
				if (!foe( ch ) || !Dungeon.level.heroFOV[cell] || Dungeon.level.distance( hero.pos, cell ) > range){
					GLog.w( Messages.get( MageCast.class, "bad_enemy", range ) );
					return -1;
				}
				return cell;
			}
			case AREA:
				if (!Dungeon.level.heroFOV[cell] || Dungeon.level.solid[cell] || Dungeon.level.distance( hero.pos, cell ) > range){
					GLog.w( Messages.get( MageCast.class, "bad_area", range ) );
					return -1;
				}
				return cell;
			case EMPTY: {
				boolean ok = cell != hero.pos && Dungeon.level.heroFOV[cell] && Dungeon.level.passable[cell] && !Dungeon.level.avoid[cell]
						&& Actor.findChar( cell ) == null && Dungeon.level.distance( hero.pos, cell ) <= range;
				//뇌격 이동은 곧은 길이 막히지 않아야 함 (적은 뚫고 지나감)
				if (ok && s == MageSpell.FLASH_STEP) ok = new Ballistica( hero.pos, cell, Ballistica.STOP_SOLID | Ballistica.STOP_TARGET ).collisionPos == cell;
				if (!ok){
					GLog.w( Messages.get( MageCast.class, "bad_empty", range ) );
					return -1;
				}
				return cell;
			}
			default:
				return hero.pos;
		}
	}

	// ─────────────────────────────── 쓰기

	private static void begin( final Hero hero, final MageSpell s, final int cell ){
		Mana m = Mana.of( hero );
		if (!m.spendMana( s.cost( hero ) )) return;
		Invisibility.dispel();
		hero.busy();
		MagusTalents.onCast( hero, s );
		if (s.school == School.WIND && s != MageSpell.WIND_WALK){
			//바람학파의 고유 효과: 순풍
			Buff.prolong( hero, Haste.class, 2f * MagusTalents.schoolMult( hero ) );
		}
		if (s.school == School.EARTH){
			//대지학파의 고유 효과: 대지의 가호
			shield( hero, Math.round( (3 + lvl( hero ) / 2f) * MagusTalents.schoolMult( hero ) ) );
		}
		if (cell != hero.pos){
			hero.sprite.zap( cell );
			MageFX.cast( hero.sprite.center(), cell, s.color() );
		} else {
			hero.sprite.operate( hero.pos );
		}
		Sample.INSTANCE.play( Assets.Sounds.ZAP, 0.9f, s.school == null ? 1.1f : 0.95f );
		switch (s){
			case MISSILE:      missile( hero, cell, false ); break;
			case SLASH:        slash( hero, cell ); break;
			case ARMOR:        armor( hero ); break;
			case BLINK:        blink( hero, cell ); break;
			case FIREBALL:     fireball( hero, cell ); break;
			case FLAME_BREATH: breath( hero, cell ); break;
			case FIRE_WALL:    fireWall( hero, cell ); break;
			case METEOR:       Delayed.cast( hero, s, cell, 2 ); done( hero ); break;
			case ICE_LANCE:    iceLance( hero, cell ); break;
			case FROST_NOVA:   frostNova( hero ); break;
			case FREEZE:       freeze( hero, cell ); break;
			case BLIZZARD:     blizzard( hero, cell ); break;
			case CHAIN:        chain( hero, cell ); break;
			case FLASH_STEP:   flashStep( hero, cell ); break;
			case STATIC_VEIL:  Buff.affect( hero, StaticVeil.class, StaticVeil.DURATION ); sparks( hero.pos, 8 ); done( hero ); break;
			case JUDGMENT:     judgment( hero ); break;
			case BOULDER:      boulder( hero, cell ); break;
			case EARTH_GRASP:  grasp( hero, cell ); break;
			case STONE_ARMOR:  shield( hero, stoneArmor( lvl( hero ) ) ); hero.sprite.emitter().burst( EarthParticle.FACTORY, 12 ); Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.7f, 1.2f ); done( hero ); break;
			case EARTHQUAKE:   quake( hero ); break;
			case BLADE_VOLLEY: volley( hero, cell, 0 ); break;
			case STEEL_SKIN:   Buff.affect( hero, SteelSkin.class, SteelSkin.DURATION ); Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 1f, 0.7f ); done( hero ); break;
			case BLADE_RING:   Buff.affect( hero, BladeRing.class ).set( BladeRing.TURNS ); Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.8f, 1.2f ); done( hero ); break;
			case SWORD_RAIN:   swordRain( hero, cell ); break;
			case WIND_BLADE:   windBlade( hero, cell ); break;
			case GUST:         gust( hero, cell ); break;
			case WIND_WALK:    windWalk( hero ); break;
			case TYPHOON:      typhoon( hero, cell ); break;
		}
	}

	private static void done( Hero hero ){
		hero.spendAndNext( 1f );
	}

	public static int lvl( Hero hero ){
		ArcaneTome t = ArcaneTome.equipped( hero );
		return t == null ? 0 : t.buffedLvl();
	}

	private static int roll( Hero hero, MageSpell s ){
		int l = lvl( hero );
		return Hero.heroDamageIntRange( s.min( l ), s.max( l ) );
	}

	//피해를 줌. 돌려줌: 맞고도 살아 있는지
	private static boolean hurt( Hero hero, Char ch, MageSpell s, float mult ){
		if (!foe( ch )) return false;
		float dmg = roll( hero, s ) * mult * MagusTalents.damageMult( hero, s );
		School sc = s.school;
		float own = 0.25f * MagusTalents.schoolMult( hero );
		//학파의 고유 효과: 화염은 불타는 적에게, 냉기는 한기·빙결에 걸린 적에게, 뇌전은 물 위의 적에게 더 큰 피해
		if (sc == School.FIRE && ch.buff( Burning.class ) != null) dmg *= 1f + own;
		if (sc == School.ICE && (ch.buff( Chill.class ) != null || ch.buff( Frost.class ) != null)) dmg *= 1f + own;
		if (sc == School.STORM && Dungeon.level.water[ch.pos] && !ch.flying) dmg *= 1f + own;
		int d = Math.max( 1, Math.round( dmg ) );
		if (sc == School.STEEL) d = Math.max( 0, d - ch.drRoll() / (s == MageSpell.BLADE_VOLLEY ? 2 : 1) );
		boolean was = ch.isAlive();
		ch.damage( d, sc == School.STEEL ? STEEL : MAGIC );
		if (ch.sprite != null) ch.sprite.flash();
		if (sc == School.STORM && ch.isAlive() && Random.Float() < 0.15f * MagusTalents.schoolMult( hero ) && !Char.hasProp( ch, Char.Property.BOSS )) Buff.prolong( ch, Paralysis.class, 1f );
		if (was && !ch.isAlive()) MagusTalents.onSpellKill( hero, ch );
		return ch.isAlive();
	}

	private static void shield( Hero hero, int amount ){
		if (amount <= 0) return;
		Buff.affect( hero, Barrier.class ).incShield( amount );
		hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( amount ), FloatingText.SHIELDING );
	}

	private static void burn( Char ch ){
		if (ch.isAlive()) Buff.affect( ch, Burning.class ).reignite( ch );
	}

	//냉기학파의 고유 효과: 냉기 마법에 맞으면 한기
	private static void chill( Char ch, float turns ){
		if (ch.isAlive() && ch.buff( Frost.class ) == null) Buff.prolong( ch, Chill.class, turns );
	}

	//둥근 범위의 칸 (벽 너머는 뺌)
	public static ArrayList<Integer> area( int center, int radius ){
		ArrayList<Integer> list = new ArrayList<>();
		boolean[] open = new boolean[Dungeon.level.length()];
		for (int i = 0; i < open.length; i++) open[i] = !Dungeon.level.solid[i];
		open[center] = true;
		PathFinder.buildDistanceMap( center, open, radius );
		for (int i = 0; i < open.length; i++) if (PathFinder.distance[i] != Integer.MAX_VALUE) list.add( i );
		return list;
	}

	private static ArrayList<Char> foesIn( Iterable<Integer> cells ){
		ArrayList<Char> list = new ArrayList<>();
		for (int c : cells){
			Char ch = Actor.findChar( c );
			if (foe( ch ) && !list.contains( ch )) list.add( ch );
		}
		return list;
	}

	private static ArrayList<Char> visibleFoes( Hero hero ){
		ArrayList<Char> list = new ArrayList<>();
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (foe( m ) && !Char.hasProp( m, Char.Property.OBJECT ) && Dungeon.level.heroFOV[m.pos]) list.add( m );
		return list;
	}

	//밀쳐 냄 (밀리지 않는 적은 그대로)
	private static void push( Char ch, int from, int power ){
		if (!ch.isAlive() || Char.hasProp( ch, Char.Property.IMMOVABLE ) || ch.pos == from) return;
		Ballistica line = new Ballistica( from, ch.pos, Ballistica.STOP_TARGET );
		Ballistica t = new Ballistica( ch.pos, line.path.get( Math.min( line.dist + 1, line.path.size() - 1 ) ), Ballistica.MAGIC_BOLT );
		WandOfBlastWave.throwChar( ch, t, power, false, false, MAGIC );
	}

	private static void sparks( int cell, int n ){
		CellEmitter.center( cell ).burst( SparkParticle.FACTORY, n );
	}

	// ─────────────────────────────── 무색 마법

	private static void missile( final Hero hero, int cell, final boolean echo ){
		final Ballistica b = new Ballistica( hero.pos, cell, Ballistica.MAGIC_BOLT );
		MagicMissile.boltFromChar( hero.sprite.parent, MagicMissile.MAGIC_MISSILE, hero.sprite, b.collisionPos, new Callback() {
			@Override
			public void call(){
				Char ch = Actor.findChar( b.collisionPos );
				if (foe( ch )){
					MageFX.burst( ch.sprite.center(), MageSpell.MISSILE.color(), false );
					Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 1, Random.Float( 0.87f, 1.15f ) );
					boolean alive = hurt( hero, ch, MageSpell.MISSILE, echo ? 0.5f : 1f );
					//겹친 마탄
					if (alive && !echo && Random.Float() < MagusTalents.echoChance( hero )){
						missile( hero, ch.pos, true );
						return;
					}
				} else {
					Dungeon.level.pressCell( b.collisionPos );
				}
				done( hero );
			}
		} );
	}

	private static void slash( final Hero hero, final int cell ){
		final Char main = Actor.findChar( cell );
		MageFX.slash( hero.sprite.center(), cell, new Callback() {
			@Override
			public void call(){
				ArrayList<Char> hit = new ArrayList<>();
				if (foe( main )) hit.add( main );
				for (int c : Lifeline.slashSides( hero.pos, cell, Dungeon.level.width(), Dungeon.level.length() )){
					Char ch = Actor.findChar( c );
					if (foe( ch ) && !hit.contains( ch )) hit.add( ch );
				}
				Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 1.25f );
				for (Char ch : hit) if (hurt( hero, ch, MageSpell.SLASH, 1f )) MagusTalents.onSlash( hero, ch );
				done( hero );
			}
		} );
	}

	private static void armor( Hero hero ){
		Buff.affect( hero, ManaArmor.class );
		BuffIndicator.refreshHero();
		shield( hero, MagusTalents.armorShield( hero ) );
		MageFX.ring( hero.sprite.center(), MageSpell.ARMOR.color() );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.8f, 1.3f );
		done( hero );
	}

	private static void blink( Hero hero, int cell ){
		Mana.of( hero ).blinkCd = blinkCooldown( hero );
		MageFX.burst( hero.sprite.center(), MageSpell.BLINK.color(), false );
		ScrollOfTeleportation.appear( hero, cell );
		Dungeon.level.occupyCell( hero );
		Dungeon.observe();
		GameScene.updateFog();
		done( hero );
	}

	// ─────────────────────────────── 화염학파

	private static void fireball( final Hero hero, int cell ){
		final Ballistica b = new Ballistica( hero.pos, cell, Ballistica.MAGIC_BOLT );
		MagicMissile.boltFromChar( hero.sprite.parent, MagicMissile.FIRE, hero.sprite, b.collisionPos, new Callback() {
			@Override
			public void call(){
				int at = b.collisionPos;
				CellEmitter.center( at ).burst( BlastParticle.FACTORY, 14 );
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f, 1.2f );
				for (int c : area( at, 1 )){
					CellEmitter.get( c ).burst( FlameParticle.FACTORY, 4 );
					if (Dungeon.level.flamable[c]) GameScene.add( Blob.seed( c, 2, com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Fire.class ) );
				}
				for (Char ch : foesIn( area( at, 1 ) )) if (hurt( hero, ch, MageSpell.FIREBALL, ch.pos == at ? 1f : 0.6f )) burn( ch );
				done( hero );
			}
		} );
	}

	private static void breath( final Hero hero, int cell ){
		final ConeAOE cone = cone( hero, cell, 4, 60, MagicMissile.FIRE_CONE );
		later( hero, cone, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.BURNING, 1f, 1f );
				for (int c : cone.cells) if (Dungeon.level.flamable[c]) GameScene.add( Blob.seed( c, 2, com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Fire.class ) );
				for (Char ch : foesIn( cone.cells )) if (hurt( hero, ch, MageSpell.FLAME_BREATH, 1f )) burn( ch );
				done( hero );
			}
		} );
	}

	//부채꼴로 퍼지는 빛
	private static ConeAOE cone( Hero hero, int cell, int dist, int degrees, int type ){
		Ballistica b = new Ballistica( hero.pos, cell, Ballistica.WONT_STOP );
		ConeAOE cone = new ConeAOE( b, dist, degrees, Ballistica.STOP_SOLID );
		for (Ballistica ray : cone.outerRays){
			((MagicMissile) hero.sprite.parent.recycle( MagicMissile.class )).reset( type, hero.sprite, ray.path.get( ray.dist ), null );
		}
		cone.cells.remove( hero.pos );
		return cone;
	}

	private static void later( Hero hero, ConeAOE cone, Callback then ){
		int end = cone.coreRay.path.get( Math.max( 0, Math.min( cone.coreRay.path.size() - 1, Math.max( 1, cone.coreRay.dist / 2 ) ) ) );
		MagicMissile.boltFromChar( hero.sprite.parent, MagicMissile.MAGIC_MISS_CONE, hero.sprite, end, then );
	}

	//고른 칸을 가운데로, 바라보는 방향을 가로지르는 다섯 칸
	private static void fireWall( Hero hero, int cell ){
		int w = Dungeon.level.width();
		int dx = Integer.signum( cell % w - hero.pos % w ), dy = Integer.signum( cell / w - hero.pos / w );
		int sx = -dy, sy = dx;
		if (sx == 0 && sy == 0) sx = 1;
		HashSet<Integer> cells = new HashSet<>();
		cells.add( cell );
		for (int side = -1; side <= 1; side += 2){
			int c = cell;
			for (int i = 0; i < 2; i++){
				int x = c % w + sx * side, y = c / w + sy * side;
				int n = x + y * w;
				if (x < 1 || y < 1 || x >= w - 1 || y >= Dungeon.level.height() - 1 || Dungeon.level.solid[n]) break;
				cells.add( n );
				c = n;
			}
		}
		for (int c : cells) GameScene.add( Blob.seed( c, 8, FlameWall.class ) );
		((FlameWall) Dungeon.level.blobs.get( FlameWall.class )).power = lvl( hero );
		Sample.INSTANCE.play( Assets.Sounds.BURNING );
		done( hero );
	}

	// ─────────────────────────────── 냉기학파

	private static void iceLance( final Hero hero, int cell ){
		final Ballistica b = new Ballistica( hero.pos, cell, Ballistica.MAGIC_BOLT );
		MageFX.bolt( MageFX.ICE, hero.sprite.center(), b.collisionPos, SnowParticle.FACTORY, new Callback() {
			@Override
			public void call(){
				Char ch = Actor.findChar( b.collisionPos );
				CellEmitter.center( b.collisionPos ).burst( MagicMissile.WhiteParticle.FACTORY, 8 );
				if (foe( ch )){
					Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.7f, 1.3f );
					if (hurt( hero, ch, MageSpell.ICE_LANCE, 1f )) chill( ch, 4f );
				} else Dungeon.level.pressCell( b.collisionPos );
				done( hero );
			}
		} );
	}

	private static void frostNova( Hero hero ){
		ArrayList<Integer> cells = area( hero.pos, 2 );
		for (int c : cells) CellEmitter.get( c ).burst( MagicMissile.WhiteParticle.FACTORY, 3 );
		MageFX.ring( hero.sprite.center(), School.ICE.color );
		Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.9f, 0.9f );
		for (Char ch : foesIn( cells )) if (hurt( hero, ch, MageSpell.FROST_NOVA, 1f )){
			chill( ch, 5f );
			if (Dungeon.level.adjacent( hero.pos, ch.pos )) Buff.prolong( ch, Roots.class, 2f );
		}
		done( hero );
	}

	private static void freeze( Hero hero, int cell ){
		Char ch = Actor.findChar( cell );
		CellEmitter.center( cell ).burst( SnowParticle.FACTORY, 12 );
		Sample.INSTANCE.play( Assets.Sounds.SHATTER, 1f, 0.7f );
		if (foe( ch ) && hurt( hero, ch, MageSpell.FREEZE, 1f )){
			//얼지 않는 적(보스 등)은 긴 한기
			if (Char.hasProp( ch, Char.Property.BOSS ) || Char.hasProp( ch, Char.Property.MINIBOSS ) || ch.isImmune( Frost.class )) chill( ch, 10f );
			else Buff.affect( ch, Frost.class, 5f );
		}
		done( hero );
	}

	private static void blizzard( Hero hero, int cell ){
		for (int c : area( cell, 2 )) GameScene.add( Blob.seed( c, 6, SnowStorm.class ) );
		((SnowStorm) Dungeon.level.blobs.get( SnowStorm.class )).power = lvl( hero );
		Sample.INSTANCE.play( Assets.Sounds.GAS, 1f, 1.4f );
		done( hero );
	}

	// ─────────────────────────────── 뇌전학파

	private static void chain( final Hero hero, int cell ){
		Char at = Actor.findChar( cell );
		final ArrayList<Char> hit = new ArrayList<>();
		ArrayList<Lightning.Arc> arcs = new ArrayList<>();
		PointF from = hero.sprite.center();
		while (at != null && hit.size() < 3){
			hit.add( at );
			arcs.add( new Lightning.Arc( from, at.sprite.center() ) );
			from = at.sprite.center();
			Char next = null;
			for (Char o : visibleFoes( hero )){
				if (hit.contains( o ) || Dungeon.level.distance( at.pos, o.pos ) > 3) continue;
				if (new Ballistica( at.pos, o.pos, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID ).collisionPos != o.pos) continue;
				if (next == null || Dungeon.level.distance( at.pos, o.pos ) < Dungeon.level.distance( at.pos, next.pos )) next = o;
			}
			at = next;
		}
		hero.sprite.parent.add( new Lightning( arcs, null ) );
		Sample.INSTANCE.play( Assets.Sounds.LIGHTNING );
		float m = 1f;
		for (Char ch : hit){
			sparks( ch.pos, 4 );
			hurt( hero, ch, MageSpell.CHAIN, m );
			m -= 0.25f;
		}
		done( hero );
	}

	private static void flashStep( Hero hero, int cell ){
		Ballistica b = new Ballistica( hero.pos, cell, Ballistica.STOP_SOLID | Ballistica.STOP_TARGET );
		HashSet<Integer> cells = new HashSet<>( b.subPath( 1, b.dist ) );
		for (int n : PathFinder.NEIGHBOURS8) cells.add( cell + n );
		PointF from = hero.sprite.center();
		hero.sprite.parent.add( new Lightning( from, DungeonTilemap.raisedTileCenterToWorld( cell ), null ) );
		hero.sprite.place( cell );
		hero.move( cell, false );
		sparks( cell, 10 );
		Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 1f, 1.2f );
		for (Char ch : foesIn( cells )) hurt( hero, ch, MageSpell.FLASH_STEP, 1f );
		Dungeon.observe();
		GameScene.updateFog();
		done( hero );
	}

	private static void judgment( Hero hero ){
		ArrayList<Char> foes = visibleFoes( hero );
		GameScene.flash( 0x40FFFFC0 );
		Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 1f, 0.8f );
		PixelScene.shake( 2, 0.4f );
		for (Char ch : foes){
			PointF at = ch.sprite.center();
			hero.sprite.parent.add( new Lightning( new PointF( at.x + Random.Float( -8, 8 ), at.y - 70 ), at, null ) );
			sparks( ch.pos, 6 );
			if (hurt( hero, ch, MageSpell.JUDGMENT, 1f ) && !Char.hasProp( ch, Char.Property.BOSS )) Buff.prolong( ch, Paralysis.class, 1f );
		}
		done( hero );
	}

	//정전기 장막: 근접해서 때린 적이 감전됨
	public static class StaticVeil extends FlavourBuff {
		public static final float DURATION = 12f;
		{ type = buffType.POSITIVE; announced = true; }

		@Override public int icon(){ return BuffIndicator.IMBUE; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 1f, 0.95f, 0.35f ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (DURATION - visualcooldown()) / DURATION ); }
		@Override public String desc(){
			int l = lvl( (Hero) target );
			return Messages.get( this, "desc", MageSpell.STATIC_VEIL.min( l ), MageSpell.STATIC_VEIL.max( l ), dispTurns() );
		}
	}

	public static void onHeroDefended( Hero hero, Char enemy ){
		if (hero.buff( StaticVeil.class ) == null || !foe( enemy ) || !Dungeon.level.adjacent( hero.pos, enemy.pos )) return;
		if (hero.sprite != null && enemy.sprite != null && hero.sprite.parent != null) hero.sprite.parent.add( new Lightning( hero.sprite.center(), enemy.sprite.center(), null ) );
		sparks( enemy.pos, 4 );
		Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.6f, 1.4f );
		if (hurt( hero, enemy, MageSpell.STATIC_VEIL, 1f ) && Random.Int( 4 ) == 0 && !Char.hasProp( enemy, Char.Property.BOSS )) Buff.prolong( enemy, Paralysis.class, 1f );
	}

	// ─────────────────────────────── 대지학파

	private static void boulder( final Hero hero, int cell ){
		final Ballistica b = new Ballistica( hero.pos, cell, Ballistica.MAGIC_BOLT );
		MageFX.bolt( MageFX.ROCK, hero.sprite.center(), b.collisionPos, EarthParticle.FACTORY, new Callback() {
			@Override
			public void call(){
				Char ch = Actor.findChar( b.collisionPos );
				CellEmitter.center( b.collisionPos ).burst( Speck.factory( Speck.ROCK ), 5 );
				Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.8f, 1.2f );
				PixelScene.shake( 1, 0.2f );
				if (foe( ch )){
					if (hurt( hero, ch, MageSpell.BOULDER, 1f )){
						Buff.prolong( ch, Cripple.class, 3f );
						push( ch, hero.pos, 1 );
					}
				} else Dungeon.level.pressCell( b.collisionPos );
				done( hero );
			}
		} );
	}

	private static void grasp( Hero hero, int cell ){
		ArrayList<Integer> cells = area( cell, 1 );
		for (int c : cells) CellEmitter.bottom( c ).burst( EarthParticle.FACTORY, 5 );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.8f, 1f );
		for (Char ch : foesIn( cells )) if (hurt( hero, ch, MageSpell.EARTH_GRASP, 1f )) Buff.prolong( ch, Roots.class, 4f );
		done( hero );
	}

	private static void quake( Hero hero ){
		ArrayList<Integer> cells = area( hero.pos, MageSpell.EARTHQUAKE.range );
		ArmsFX.ring( ArmsFX.QUAKE, hero.sprite );
		PixelScene.shake( 4, 0.7f );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS );
		for (int c : cells) if (Random.Int( 3 ) == 0 && Dungeon.level.heroFOV[c]) CellEmitter.get( c ).start( Speck.factory( Speck.ROCK ), 0.07f, 3 );
		for (Char ch : foesIn( cells )) if (hurt( hero, ch, MageSpell.EARTHQUAKE, 1f )) Buff.prolong( ch, Cripple.class, 6f );
		done( hero );
	}

	// ─────────────────────────────── 강철학파

	//칼날 세 자루를 차례로. 목표가 쓰러지면 남은 칼날은 가까운 적에게
	private static void volley( final Hero hero, final int cell, final int n ){
		Char t = Actor.findChar( cell );
		if (!foe( t )){
			t = null;
			for (Char o : visibleFoes( hero )) if (t == null || Dungeon.level.distance( cell, o.pos ) < Dungeon.level.distance( cell, t.pos )) t = o;
		}
		if (n >= 3 || t == null){
			done( hero );
			return;
		}
		final Char to = t;
		MageFX.bolt( MageFX.BLADE, hero.sprite.center(), to.pos, null, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.8f, 1.2f + 0.1f * n );
				if (to.isAlive()) hurt( hero, to, MageSpell.BLADE_VOLLEY, 1f );
				volley( hero, cell, n + 1 );
			}
		} );
	}

	//강철 피부: 받는 피해 감소
	public static class SteelSkin extends FlavourBuff {
		public static final float DURATION = 10f, REDUCTION = 0.35f;
		{ type = buffType.POSITIVE; announced = true; }

		@Override public int icon(){ return BuffIndicator.ARMOR; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0.8f, 0.85f, 1f ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (DURATION - visualcooldown()) / DURATION ); }
		@Override public String desc(){ return Messages.get( this, "desc", Math.round( 100 * REDUCTION ), dispTurns() ); }
	}

	//Hero.damage: 강철 피부
	public static int reduceDamage( Hero hero, int dmg ){
		return dmg > 0 && hero.buff( SteelSkin.class ) != null ? Math.max( 1, Math.round( dmg * (1f - SteelSkin.REDUCTION) ) ) : dmg;
	}

	//강철학파의 고유 효과: 마도서를 장착하고 있으면 방어력 증가
	public static int drBonus( Hero hero ){
		if (School.of( hero ) != School.STEEL || ArcaneTome.equipped( hero ) == null) return 0;
		return Random.NormalIntRange( 0, Math.round( (2 + lvl( hero ) / 2f) * MagusTalents.schoolMult( hero ) ) );
	}

	//칼날 회전: 매 턴 인접한 적을 벰
	public static class BladeRing extends Buff {
		public static final int TURNS = 6;
		{ type = buffType.POSITIVE; announced = true; }

		private int left = 0;
		private MageFX.Orbit orbit;

		public void set( int turns ){
			left = turns;
			//쓴 턴은 세지 않음
			postpone( 1f );
		}

		@Override
		public boolean act(){
			Hero hero = (Hero) target;
			boolean any = false;
			for (int n : PathFinder.NEIGHBOURS8){
				Char ch = Actor.findChar( hero.pos + n );
				if (!foe( ch )) continue;
				any = true;
				hurt( hero, ch, MageSpell.BLADE_RING, 1f );
			}
			if (any) Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.7f, 1.3f );
			if (--left <= 0) detach();
			spend( TICK );
			return true;
		}

		@Override public int icon(){ return BuffIndicator.WEAPON; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 0.8f, 0.85f, 1f ); }
		@Override public String iconTextDisplay(){ return Integer.toString( left ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (TURNS - left) / (float) TURNS ); }
		@Override public String desc(){
			int l = lvl( (Hero) target );
			return Messages.get( this, "desc", MageSpell.BLADE_RING.min( l ), MageSpell.BLADE_RING.max( l ), left );
		}
		@Override public void fx( boolean on ){
			if (on) orbit = MageFX.Orbit.on( target.sprite );
			else if (orbit != null){ orbit.killAndErase(); orbit = null; }
		}
		@Override public void storeInBundle( Bundle bundle ){ super.storeInBundle( bundle ); bundle.put( "left", left ); }
		@Override public void restoreFromBundle( Bundle bundle ){ super.restoreFromBundle( bundle ); left = bundle.getInt( "left" ); }
	}

	private static void swordRain( final Hero hero, final int cell ){
		final ArrayList<Integer> cells = area( cell, 2 );
		int n = 0;
		for (int c : cells) MageFX.fallingBlade( c, 0.03f * (n++ % 9) );
		Sample.INSTANCE.playDelayed( Assets.Sounds.HIT_SLASH, 0.3f, 1f, 0.8f );
		MageFX.after( hero.sprite, 0.45f, new Callback() {
			@Override
			public void call(){
				PixelScene.shake( 2, 0.4f );
				for (Char ch : foesIn( cells )) if (hurt( hero, ch, MageSpell.SWORD_RAIN, 1f )) Buff.affect( ch, Bleeding.class ).set( 3 + lvl( hero ) );
				done( hero );
			}
		} );
	}

	// ─────────────────────────────── 바람학파

	private static void windBlade( final Hero hero, int cell ){
		final Ballistica b = new Ballistica( hero.pos, cell, Ballistica.STOP_SOLID );
		final int dist = Math.max( 1, Math.min( b.dist, MageSpell.WIND_BLADE.range ) );
		final int end = b.path.get( Math.min( dist, b.path.size() - 1 ) );
		MageFX.bolt( MageFX.WIND, hero.sprite.center(), end, null, new Callback() {
			@Override
			public void call(){
				ArrayList<Integer> cells = new ArrayList<>( b.subPath( 1, Math.min( dist, b.path.size() - 1 ) ) );
				Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.9f, 1.4f );
				for (Char ch : foesIn( cells )) hurt( hero, ch, MageSpell.WIND_BLADE, 1f );
				done( hero );
			}
		} );
	}

	private static void gust( final Hero hero, int cell ){
		final ConeAOE cone = cone( hero, cell, 3, 90, MagicMissile.FORCE_CONE );
		later( hero, cone, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.6f );
				ArrayList<Char> hit = foesIn( cone.cells );
				//먼 적부터 밀어야 서로 막지 않음
				java.util.Collections.sort( hit, new java.util.Comparator<Char>() {
					@Override
					public int compare( Char a, Char o ){
						return Dungeon.level.distance( hero.pos, o.pos ) - Dungeon.level.distance( hero.pos, a.pos );
					}
				} );
				for (Char ch : hit) if (hurt( hero, ch, MageSpell.GUST, 1f )) push( ch, hero.pos, 3 );
				done( hero );
			}
		} );
	}

	private static void windWalk( Hero hero ){
		Buff.prolong( hero, Haste.class, WIND_WALK_TURNS );
		Buff.prolong( hero, Levitation.class, WIND_WALK_TURNS );
		ArmsFX.ring( ArmsFX.WIND_RING, hero.sprite );
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 1.3f );
		done( hero );
	}

	private static void typhoon( Hero hero, int cell ){
		ArrayList<Integer> cells = area( cell, 3 );
		ArrayList<Char> hit = foesIn( cells );
		MageFX.ring( DungeonTilemap.raisedTileCenterToWorld( cell ), School.WIND.color );
		WandOfBlastWave.BlastWave.blast( cell, 5f, School.WIND.color );
		for (int c : cells) if (Dungeon.level.heroFOV[c]) CellEmitter.get( c ).burst( Speck.factory( Speck.WOOL ), 1 );
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.5f );
		Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.6f, 1.3f );
		//가까운 적부터 가운데로 끌려옴
		for (Char ch : hit){
			if (!hurt( hero, ch, MageSpell.TYPHOON, 1f )) continue;
			Buff.prolong( ch, Vertigo.class, 3f );
			if (ch.pos != cell && !Char.hasProp( ch, Char.Property.IMMOVABLE )) WandOfBlastWave.throwChar( ch, new Ballistica( ch.pos, cell, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID ), Math.min( 2, Dungeon.level.distance( ch.pos, cell ) ), false, false, MAGIC );
		}
		done( hero );
	}

	// ─────────────────────────────── 자리에 남는 마법

	//적에게만 해로운 자리: 턴마다 한 겹씩 사라짐
	public static abstract class Field extends Blob {
		public int power = 0;

		protected abstract MageSpell spell();
		protected abstract void touch( Char ch );

		@Override
		protected void evolve(){
			volume = 0;
			for (int i = area.left; i < area.right; i++){
				for (int j = area.top; j < area.bottom; j++){
					int cell = i + j * Dungeon.level.width();
					off[cell] = 0;
					if (cur[cell] <= 0) continue;
					Char ch = Actor.findChar( cell );
					if (foe( ch )){
						Hero h = Dungeon.hero;
						float mult = MagusTalents.damageMult( h, spell() );
						int d = Math.max( 1, Math.round( Random.NormalIntRange( spell().min( power ), spell().max( power ) ) * mult ) );
						boolean was = ch.isAlive();
						ch.damage( d, MAGIC );
						if (was && !ch.isAlive()) MagusTalents.onSpellKill( h, ch );
						else touch( ch );
					}
					off[cell] = cur[cell] - 1;
					volume += off[cell];
				}
			}
		}

		@Override public void storeInBundle( Bundle bundle ){ super.storeInBundle( bundle ); bundle.put( "power", power ); }
		@Override public void restoreFromBundle( Bundle bundle ){ super.restoreFromBundle( bundle ); power = bundle.getInt( "power" ); }
		@Override public String tileDesc(){ return Messages.get( this, "desc" ); }
	}

	public static class FlameWall extends Field {
		@Override protected MageSpell spell(){ return MageSpell.FIRE_WALL; }
		@Override protected void touch( Char ch ){ burn( ch ); }
		@Override public void use( BlobEmitter emitter ){
			super.use( emitter );
			emitter.pour( FlameParticle.FACTORY, 0.03f );
		}
	}

	public static class SnowStorm extends Field {
		@Override protected MageSpell spell(){ return MageSpell.BLIZZARD; }
		@Override protected void touch( Char ch ){ chill( ch, 3f ); }
		@Override public void use( BlobEmitter emitter ){
			super.use( emitter );
			emitter.pour( Speck.factory( Speck.BLIZZARD, true ), 0.4f );
		}
	}

	//조금 뒤에 떨어지는 마법 (유성 낙하): 떨어질 자리를 표시해 둠
	public static class Delayed extends FlavourBuff {
		{ revivePersists = false; }
		private int cell, depth, branch;

		public static void cast( Hero hero, MageSpell s, int cell, int turns ){
			Delayed d = Buff.append( hero, Delayed.class, turns );
			d.cell = cell;
			d.depth = Dungeon.depth;
			d.branch = Dungeon.branch;
			for (int c : area( cell, 2 )){
				com.shatteredpixel.shatteredpixeldungeon.effects.TargetedCell tc = GameScene.targetedCell( c, s.color(), turns );
				if (tc != null) tc.pure();
			}
			CellEmitter.center( cell ).burst( FlameParticle.FACTORY, 6 );
			Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 0.7f );
		}

		@Override
		public boolean act(){
			detach();
			if (depth != Dungeon.depth || branch != Dungeon.branch || !(target instanceof Hero)) return true;
			Hero hero = (Hero) target;
			ArrayList<Integer> cells = area( cell, 2 );
			MageFX.meteor( cell );
			PixelScene.shake( 4, 0.6f );
			Sample.INSTANCE.play( Assets.Sounds.BLAST );
			for (int c : cells){
				if (Dungeon.level.heroFOV[c]) CellEmitter.get( c ).burst( FlameParticle.FACTORY, 6 );
				if (Dungeon.level.flamable[c]) GameScene.add( Blob.seed( c, 2, com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Fire.class ) );
			}
			for (Char ch : foesIn( cells )) if (hurt( hero, ch, MageSpell.METEOR, Dungeon.level.distance( cell, ch.pos ) <= 1 ? 1f : 0.7f )) burn( ch );
			return true;
		}

		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "cell", cell ); b.put( "depth", depth ); b.put( "branch", branch ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); cell = b.getInt( "cell" ); depth = b.getInt( "depth" ); branch = b.getInt( "branch" ); }
	}
}
