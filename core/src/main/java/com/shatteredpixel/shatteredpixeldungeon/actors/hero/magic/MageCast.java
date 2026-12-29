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

import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AllyBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LostInventory;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.actors.elemental.ElementalDamage;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.MagusTalents;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.Lifeline;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.BlobEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.SheetFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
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

	//밀쳐냄·끌어당김의 근원 (피해 갈래와는 상관없음)
	static class Push {}
	static final Push PUSH = new Push();

	//마도사의 마법은 모두 속성 피해 (12-26, 사용자 요청): 마법 면역에 막히지 않아 항마의 강화 개체에게도 절반은 들어감
	public static ElementalDamage element( School s ){
		if (s == null) return new ElementalDamage.Mana();
		switch (s){
			case FIRE:    return new ElementalDamage.Fire();
			case ICE:     return new ElementalDamage.Ice();
			case STORM:   return new ElementalDamage.Shock();
			case EARTH:   return new ElementalDamage.Earth();
			case STEEL:   return new ElementalDamage.Steel();
			case WIND:    return new ElementalDamage.Wind();
			case STAR:    return new ElementalDamage.Star();
			case ECLIPSE: return new ElementalDamage.Dark();
			case WATER:   return new ElementalDamage.Water();
			case MOON:    return new ElementalDamage.Moon();
			case SUN:     return new ElementalDamage.Sun();
			default:      return new ElementalDamage.Mana();
		}
	}

	//학파 하나로 싸우는 영웅이라, 같은 속성에 면역인 적(불·얼음·번개 정령 등)에게도 절반은 들어감
	public static final float SAME_ELEMENT = 0.5f;

	static void strike( Char ch, int dmg, School s ){
		ElementalDamage type = element( s );
		Class<?> rc = type.legacyResist();
		float f = rc == null ? 1f : ch.isImmune( rc ) ? SAME_ELEMENT : Math.max( SAME_ELEMENT, ch.resist( rc ) );
		ch.damage( dmg <= 0 ? 0 : Math.max( 1, Math.round( dmg * f ) ), type );
	}

	public static final float WIND_WALK_TURNS = 6f;

	public static int blinkCooldown( Hero hero ){ return 6; }
	public static int stoneArmor( int lvl ){ return 10 + 3 * lvl; }
	//별빛 장막: 별 하나마다
	public static int starVeil( int lvl ){ return 4 + lvl; }
	//학파의 고유 효과: 별 하나마다 +5% · 해로운 효과 하나마다 +10%(셋까지)
	public static final float STAR_BONUS = 0.05f, CURSE_BONUS = 0.10f;
	//수류학파: 물 위에 서 있으면 마나 소모 -25%
	public static final float WATER_SAVE = 0.25f;
	public static boolean onWater( Hero hero ){ return hero != null && Dungeon.level != null && !hero.flying && hero.pos < Dungeon.level.length() && Dungeon.level.water[hero.pos]; }
	public static int cleanseShield( int lvl ){ return 6 + 2 * lvl; }

	// ─────────────────────────────── 쓰기 전에

	//쓸 수 없으면 까닭을 알려 줌
	private static String blocked( Hero hero, MageSpell s ){
		ArcaneTome tome = ArcaneTome.equipped( hero );
		if (tome == null && !bare( s )) return "need_tome";
		if (hero.buff( MagicImmune.class ) != null) return "no_magic";
		if (MageGrand.is( hero ) && s.school != null && s.school.knownBy( hero ) && !s.owned( hero )) return "not_engraved";
		if (!s.learned( hero )) return "not_learned";
		Mana m = Mana.of( hero );
		if (m == null || m.current() < s.cost( hero )) return "no_mana";
		if (s == MageSpell.BLINK && m.blinkCd > 0) return "blink_wait";
		if (s == MageSpell.BLINK && hero.rooted) return "rooted";
		//별자리를 쓰는 마법: 떠 있는 별이 있어야 함
		if (s == MageSpell.STAR_LINK && Constellation.of( hero ).size() < 2) return "few_stars";
		if ((s == MageSpell.STAR_VEIL || s == MageSpell.SUPERNOVA || s == MageSpell.STAR_VOLLEY) && Constellation.of( hero ).isEmpty()) return "no_star";
		if (s == MageSpell.SUN_EMBRACE && MageSun.Sunlet.size( hero ) == 0) return "no_sun";
		String b = MageBattle.blocked( hero, s );
		if (b != null) return b;
		return MageGrand.blocked( hero, s );
	}

	//마도서 없이도 스스로의 힘으로 쓸 수 있는 마법 (12-26, 사용자 요청): 무색 마법과, 학파를 익히자마자 얻는 둘
	public static boolean bare( MageSpell s ){ return s.school == null || s.order < 2 && s.school != School.GRAND; }

	//마도서를 장착하지 않으면 강화 수치는 절반만, 피해는 -20%
	public static final float BARE_MULT = 0.8f;
	public static float bareMult( Hero hero ){ return ArcaneTome.equipped( hero ) == null ? BARE_MULT : 1f; }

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

	//조준 중이면 겨눈 적에게 바로 씀 (행동 버튼). 돌려줌: 썼는지
	public static boolean fireAimed(){
		if (aiming == null || aimTarget == null || !aimTarget.isAlive() || !Dungeon.level.heroFOV[aimTarget.pos]) return false;
		int cell = QuickSlotButton.autoAim( aimTarget, ArcaneTome.held( Dungeon.hero ) );
		GameScene.handleCell( cell != -1 ? cell : aimTarget.pos );
		return true;
	}

	//마도서 칸의 자동 조준이 노릴 자리: 날아가는 마법은 길이 막히는지 보고, 나머지는 고른 칸에 그대로 닿음
	public static int aimPos( Hero user, int dst ){
		if (aiming != null && aiming.aim == MageSpell.Aim.BOLT && !aiming.piercing()) return new Ballistica( user.pos, dst, Ballistica.MAGIC_BOLT ).collisionPos;
		return dst;
	}

	public static void use( final Hero hero, final MageSpell s ){
		if (hero == null || !hero.ready) return;
		if (aiming == s && fireAimed()) return;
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
			//마도서가 퀵슬롯에 있으면 성서·성배처럼 그 칸에 조준 표시가 뜨고, 그 칸을 한 번 더 누르면 바로 발사 (12-26, 사용자 요청)
			ArcaneTome tome = ArcaneTome.held( hero );
			int skill = com.shatteredpixel.shatteredpixeldungeon.items.SkillSlot.find( s );
			if (skill != -1) QuickSlotButton.useTargeting( skill );
			else if (tome != null && Dungeon.quickslot.contains( tome )) QuickSlotButton.useTargeting( Dungeon.quickslot.getSlot( tome ) );
			else MageFX.mark( suggest.sprite );
		}
	}

	private static Char nearest( Hero hero, MageSpell s ){
		int range = s.range( hero );
		Char last = QuickSlotButton.lastTarget;
		//이미 층에서 사라진 적(죽지 않고 없어진 것)은 겨누지 않음
		if (foe( last ) && Actor.chars().contains( last ) && Dungeon.level.distance( hero.pos, last.pos ) <= range && Dungeon.level.heroFOV[last.pos]) return last;
		Char best = null;
		for (Mob m : Dungeon.level.mobs){
			if (s == MageSpell.MAGE_HAND && MageFree.unreachable( hero, m.pos ) != null) continue;   //끌어당길 수 있는 적만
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
				if (s == MageSpell.FLASH_DASH && MageBattle.landing( hero, cell ) == -1){
					GLog.w( Messages.get( MageCast.class, "bad_dash" ) );
					return -1;
				}
				return cell;
			}
			case AREA:
				if (!Dungeon.level.heroFOV[cell] || Dungeon.level.solid[cell] || Dungeon.level.distance( hero.pos, cell ) > range){
					GLog.w( Messages.get( MageCast.class, "bad_area", range ) );
					return -1;
				}
				if (s == MageSpell.MAGE_HAND && MageFree.unreachable( hero, cell ) != null){
					GLog.w( Messages.get( MageCast.class, MageFree.unreachable( hero, cell ) ) );
					return -1;
				}
				return cell;
			case EMPTY: {
				boolean ok = cell != hero.pos && Dungeon.level.heroFOV[cell] && Dungeon.level.passable[cell] && !Dungeon.level.avoid[cell]
						&& Actor.findChar( cell ) == null && Dungeon.level.distance( hero.pos, cell ) <= range;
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
		com.shatteredpixel.shatteredpixeldungeon.actors.mobs.LibraryMobs.noise( hero.pos, com.shatteredpixel.shatteredpixeldungeon.actors.mobs.LibraryMobs.LOUD );   //도서관의 사서
		Invisibility.dispel();
		hero.busy();
		MagusTalents.onCast( hero, s );
		MageArts.onCast( hero, s );
		MageMoon.onCast( hero, s );
		MageSun.onCast( hero, s );
		MageBattle.onCast( hero, s );
		MageGrand.onCast( hero, s );
		MageFree.Quicken.onCast( hero, s );
		if (s.school == School.WIND && s != MageSpell.WIND_WALK){
			//폭풍학파의 고유 효과: 순풍
			Buff.prolong( hero, Haste.class, 2f * MagusTalents.schoolMult( hero ) );
		}
		if (s.school == School.EARTH){
			//대지학파의 고유 효과: 대지의 가호
			shield( hero, Math.round( (3 + lvl( hero ) / 2f) * MagusTalents.schoolMult( hero ) ) );
		}
		if (cell != hero.pos && MageBattle.swings( s )) hero.sprite.swing( cell );
		else if (cell != hero.pos){
			hero.sprite.zap( cell );
			MageFX.cast( hero.sprite, cell, s.school );
		} else {
			hero.sprite.gesture( hero.pos );
			//제 그림이 바닥이나 몸을 채우는 마법은 마법진을 빼거나 옅게 (겹쳐서 난잡하지 않게)
			float circle = 0.4f;
			if (s == MageSpell.JUDGMENT || s == MageSpell.BLADE_RING) circle = 0.9f;
			if (s == MageSpell.PULSE || s == MageSpell.SENSE || s == MageSpell.QUICKEN || s == MageSpell.SPELL_WARD) circle = 0;
			if (s == MageSpell.FROST_NOVA || s == MageSpell.EARTHQUAKE || s == MageSpell.WIND_WALK || s == MageSpell.STAR_VEIL || s == MageSpell.DREAD_WHISPER || s == MageSpell.CLEANSE) circle = 0;
			if (s.advanced()) circle = MageArts.circle( s );
			if (s.school == School.MOON || s.school == School.SUN || s.school == School.BATTLE) circle = s == MageSpell.SILVER_MIRROR || s == MageSpell.MOON_SONATA ? 0.5f : 0;
			MageFX.circle( hero.sprite, s.school, circle );
		}
		if (MageGrand.is( hero ) && s.school != null) com.shatteredpixel.shatteredpixeldungeon.effects.GrandFX.cast( hero.sprite, s );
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
			case STORM_ORB:    stormOrb( hero, cell ); break;
			case STATIC_VEIL:  Buff.affect( hero, StaticVeil.class, StaticVeil.DURATION ); body( hero, FxSheet.S_VEIL ); Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.5f, 1.6f ); done( hero ); break;
			case JUDGMENT:     judgment( hero ); break;
			case BOULDER:      boulder( hero, cell ); break;
			case EARTH_GRASP:  grasp( hero, cell ); break;
			case STONE_ARMOR:  shield( hero, stoneArmor( lvl( hero ) ) ); body( hero, FxSheet.E_ARMOR ); Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.7f, 1.2f ); done( hero ); break;
			case EARTHQUAKE:   quake( hero ); break;
			case BLADE_VOLLEY: volley( hero, cell, 0 ); break;
			case STEEL_SKIN:   Buff.affect( hero, SteelSkin.class, SteelSkin.DURATION ); body( hero, FxSheet.T_SKIN ); Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 1f, 0.7f ); done( hero ); break;
			case BLADE_RING:   Buff.affect( hero, BladeRing.class ).set( BladeRing.TURNS ); Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.8f, 1.2f ); done( hero ); break;
			case SWORD_RAIN:   swordRain( hero, cell ); break;
			case WIND_BLADE:   windBlade( hero, cell ); break;
			case GUST:         gust( hero, cell ); break;
			case WIND_WALK:    windWalk( hero ); break;
			case TYPHOON:      typhoon( hero, cell ); break;
			case STARFALL:     starfall( hero, cell ); break;
			case STAR_LINK:    starLink( hero ); break;
			case STAR_VEIL:    starVeil( hero ); break;
			case SUPERNOVA:    supernova( hero ); break;
			case SHADE_HAND:   shadeHand( hero, cell ); break;
			case LIFE_DRAIN:   lifeDrain( hero, cell ); break;
			case DREAD_WHISPER: whisper( hero ); break;
			case ECLIPSE:      eclipse( hero, cell ); break;
			case WATER_JET:    waterJet( hero, cell ); break;
			case SURGE:        wave( hero, cell, s, 1, 2, FxSheet.Q_WAVE, 170f ); break;
			case CLEANSE:      cleanse( hero ); break;
			case TIDAL_WAVE:   wave( hero, cell, s, 2, 4, FxSheet.Q_TIDAL, 200f ); break;
			default:
				if (s.school == School.MOON) MageMoon.cast( hero, s, cell );
				else if (s.school == School.SUN) MageSun.cast( hero, s, cell );
				else if (s.school == School.BATTLE) MageBattle.cast( hero, s, cell );
				else if (s == MageSpell.COLLAPSE) MageGrand.cast( hero, cell );
				else if (s.school == null) MageFree.cast( hero, s, cell );
				else MageArts.cast( hero, s, cell );
				break;
		}
	}

	static void done( Hero hero ){
		MageMoon.onDone( hero );
		MageBattle.onDone( hero );
		hero.spendAndNext( MageFree.Quicken.free( hero ) ? 0f : 1f );   //무영창이면 턴을 쓰지 않음
	}

	//몸을 감싸는 그림 (시전자를 따라다님)
	static void body( Hero hero, FxSheet fx ){
		new SheetFX( fx ).on( hero.sprite, 0, 0 ).show();
	}

	public static int lvl( Hero hero ){
		ArcaneTome t = ArcaneTome.equipped( hero );
		if (t != null) return t.buffedLvl();
		t = ArcaneTome.held( hero );
		return t == null ? 0 : Math.max( 0, t.buffedLvl() / 2 );
	}

	static int roll( Hero hero, MageSpell s ){
		int l = lvl( hero );
		return Hero.heroDamageIntRange( s.min( l ), s.max( l ) );
	}

	//피해를 줌. 돌려줌: 맞고도 살아 있는지
	static boolean hurt( Hero hero, Char ch, MageSpell s, float mult ){
		if (!foe( ch )) return false;
		float dmg = roll( hero, s ) * mult * MagusTalents.damageMult( hero, s );
		School sc = s.school;
		float own = 0.25f * MagusTalents.schoolMult( hero );
		//학파의 고유 효과: 화염은 불타는 적에게, 냉기는 한기·빙결에 걸린 적에게, 뇌전은 물 위의 적에게 더 큰 피해
		if (sc == School.FIRE && ch.buff( Burning.class ) != null) dmg *= 1f + own;
		if (sc == School.ICE && (ch.buff( Chill.class ) != null || ch.buff( Frost.class ) != null)) dmg *= 1f + own;
		if (sc == School.STORM && Dungeon.level.water[ch.pos] && !ch.flying) dmg *= 1f + own;
		//성좌의 탑은 떠 있는 별마다, 월식 결사는 적에게 걸린 해로운 효과마다 (월식은 두 배)
		if (sc == School.STAR) dmg *= 1f + STAR_BONUS * Constellation.of( hero ).size() * MagusTalents.schoolMult( hero );
		if (sc == School.ECLIPSE) dmg *= 1f + CURSE_BONUS * curses( ch ) * MagusTalents.schoolMult( hero ) * (s == MageSpell.ECLIPSE ? 2f : 1f);
		//월광학파는 보름달에 시전한 마법과 잠든 적에게, 태양학파는 언데드와 악마에게
		dmg *= MageMoon.damageMult( hero, s );
		//대마법사는 모인 원소 구슬마다
		dmg *= MageGrand.damageMult( hero, s );
		if (sc == School.MOON && MageMoon.asleep( ch )) dmg *= MageMoon.SLEEP_MULT;
		if (sc == School.SUN && MageSun.unholy( ch )) dmg *= 1f + own;
		int d = Math.max( 1, Math.round( dmg ) );
		if (sc == School.STEEL) d = Math.max( 0, d - ch.drRoll() / (s == MageSpell.BLADE_VOLLEY || s == MageSpell.GREATSWORD ? 2 : 1) );
		boolean was = ch.isAlive();
		strike( ch, d, sc );
		if (ch.sprite != null) ch.sprite.flash();
		if (sc != null && sc != School.GRAND && MageGrand.is( hero )) com.shatteredpixel.shatteredpixeldungeon.effects.GrandFX.hit( ch.sprite, sc );
		if (sc == School.STORM && ch.isAlive() && Random.Float() < 0.15f * MagusTalents.schoolMult( hero ) && !Char.hasProp( ch, Char.Property.BOSS )) Buff.prolong( ch, Paralysis.class, 1f );
		if (was && !ch.isAlive()) MagusTalents.onSpellKill( hero, ch );
		return ch.isAlive();
	}

	static void shield( Hero hero, int amount ){
		if (amount <= 0) return;
		Buff.affect( hero, Barrier.class ).incShield( amount );
		hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( amount ), FloatingText.SHIELDING );
	}

	static void burn( Char ch ){
		if (ch.isAlive()) Buff.affect( ch, Burning.class ).reignite( ch );
	}

	//빙결학파의 고유 효과: 냉기 마법에 맞으면 한기
	static void chill( Char ch, float turns ){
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

	static ArrayList<Char> foesIn( Iterable<Integer> cells ){
		ArrayList<Char> list = new ArrayList<>();
		for (int c : cells){
			Char ch = Actor.findChar( c );
			if (foe( ch ) && !list.contains( ch )) list.add( ch );
		}
		return list;
	}

	static ArrayList<Char> visibleFoes( Hero hero ){
		ArrayList<Char> list = new ArrayList<>();
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (foe( m ) && !Char.hasProp( m, Char.Property.OBJECT ) && Dungeon.level.heroFOV[m.pos]) list.add( m );
		return list;
	}

	//밀쳐 냄 (밀리지 않는 적은 그대로)
	static void push( Char ch, int from, int power ){
		if (!ch.isAlive() || Char.hasProp( ch, Char.Property.IMMOVABLE ) || ch.pos == from) return;
		Ballistica line = new Ballistica( from, ch.pos, Ballistica.STOP_TARGET );
		Ballistica t = new Ballistica( ch.pos, line.path.get( Math.min( line.dist + 1, line.path.size() - 1 ) ), Ballistica.MAGIC_BOLT );
		WandOfBlastWave.throwChar( ch, t, power, false, false, PUSH );
	}


	// ─────────────────────────────── 수류학파

	//바닥을 물로 적심 (원작의 물 정령 양조액처럼 — 풀과 잿더미도 물이 되고 불은 꺼짐)
	static void wet( java.util.Collection<Integer> cells ){
		int drops = cells.size() > 12 ? 1 : 3;
		Blob fire = Dungeon.level.blobs.get( com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Fire.class ), wall = Dungeon.level.blobs.get( FlameWall.class );
		for (int c : cells){
			if (!Dungeon.level.insideMap( c )) continue;
			if (fire != null) fire.clear( c );
			if (wall != null) wall.clear( c );
			if (Dungeon.level.setCellToWater( false, c ) && Dungeon.level.heroFOV[c]) Splash.at( MageFX.floor( c ), 0x5BC1E3, drops );
		}
		Dungeon.observe();
		GameScene.updateFog();
	}

	//한 칸과 그 네 이웃
	static ArrayList<Integer> spot( int cell ){
		ArrayList<Integer> l = new ArrayList<>();
		l.add( cell );
		for (int n : PathFinder.NEIGHBOURS4) l.add( cell + n );
		return l;
	}

	private static void waterJet( final Hero hero, int cell ){
		final int at = new Ballistica( hero.pos, cell, Ballistica.MAGIC_BOLT ).collisionPos;
		final PointF from = hero.sprite.center(), to = MageFX.middle( at );
		MageFX.streak( FxSheet.Q_STREAM, from, to, 6, 0.04f, 0.011f );
		Sample.INSTANCE.play( Assets.Sounds.WATER, 1f, 0.8f );
		MageFX.after( hero.sprite, 0.08f + 0.011f * PointF.distance( from, to ) / 6, new Callback() {
			@Override
			public void call(){
				MageFX.play( FxSheet.Q_HIT, to );
				Sample.INSTANCE.play( Assets.Sounds.WATER, 1f, 1.2f );
				Char ch = Actor.findChar( at );
				wet( spot( at ) );
				if (foe( ch )){
					if (hurt( hero, ch, MageSpell.WATER_JET, 1f )) sweep( ch, hero.pos, ch.pos, 1, false );
				} else Dungeon.level.pressCell( at );
				done( hero );
			}
		} );
	}

	//from에서 to로 가는 쪽으로 나란히 떠밀림. slam: 벽이나 다른 적에게 부딪히면 피해와 기절
	static void sweep( Char ch, int from, int to, int power, boolean slam ){
		if (!ch.isAlive() || Char.hasProp( ch, Char.Property.IMMOVABLE )) return;
		int w = Dungeon.level.width(), h = Dungeon.level.height(), dx = to % w - from % w, dy = to / w - from / w, far = Math.max( Math.abs( dx ), Math.abs( dy ) );
		if (far == 0) return;
		int x = Math.max( 0, Math.min( w - 1, ch.pos % w + Math.round( dx * 9f / far ) ) ), y = Math.max( 0, Math.min( h - 1, ch.pos / w + Math.round( dy * 9f / far ) ) );
		if (x + y * w == ch.pos) return;
		WandOfBlastWave.throwChar( ch, new Ballistica( ch.pos, x + y * w, Ballistica.MAGIC_BOLT ), power, false, slam, PUSH );
	}

	//파도와 해일: half만큼 양옆으로 넓은 길을 휩쓸며 적을 한 방향으로 떠밂
	private static void wave( final Hero hero, final int cell, final MageSpell s, int half, final int power, FxSheet fx, float speed ){
		final ArrayList<Integer> mid = MageArts.lane( hero, cell, s.range, 0 ), cells = MageArts.lane( hero, cell, s.range, half );
		final int end = mid.get( mid.size() - 1 );
		//물마루가 시전자의 바로 앞에서 일어남
		PointF from = hero.sprite.center(), to = MageFX.middle( end );
		float far = PointF.distance( from, to ), ahead = Math.min( far * 0.5f, half > 1 ? 26 : 14 );
		from = new PointF( from.x + (to.x - from.x) / far * ahead, from.y + (to.y - from.y) / far * ahead );
		float time = (far - ahead) / speed;
		Sample.INSTANCE.play( Assets.Sounds.WATER, 1f, half > 1 ? 0.5f : 0.7f );
		if (half > 1) PixelScene.shake( 3, time + 0.2f );
		MageFX.after( hero.sprite, 0.35f * time, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.BLAST, half( s ) ? 0.5f : 0.9f, half( s ) ? 1.6f : 0.9f );
				wet( cells );
				for (Char ch : MageArts.farFirst( hero, foesIn( cells ) )) if (hurt( hero, ch, s, 1f )) sweep( ch, hero.pos, cell, power, s == MageSpell.TIDAL_WAVE );
			}
			private boolean half( MageSpell m ){ return m == MageSpell.SURGE; }
		} );
		MageFX.fly( fx, from, to, speed, School.WATER.color, new Callback() {
			@Override
			public void call(){
				MageFX.play( FxSheet.Q_HIT, end );
				done( hero );
			}
		} );
	}

	//정화의 물결: 몸에 걸린 해로운 효과를 씻어 냄
	private static void cleanse( Hero hero ){
		for (Buff b : hero.buffs().toArray( new Buff[0] )){
			if (b.type == Buff.buffType.NEGATIVE && !(b instanceof AllyBuff) && !(b instanceof LostInventory)) b.detach();
		}
		shield( hero, cleanseShield( lvl( hero ) ) );
		body( hero, FxSheet.Q_CLEANSE );
		wet( area( hero.pos, 1 ) );
		Sample.INSTANCE.play( Assets.Sounds.WATER, 1f, 1.3f );
		BuffIndicator.refreshHero();
		done( hero );
	}

	// ─────────────────────────────── 무색 마법

	private static void missile( final Hero hero, int cell, final boolean echo ){
		final Ballistica b = new Ballistica( hero.pos, cell, Ballistica.MAGIC_BOLT );
		MageFX.fly( FxSheet.A_BOLT, hero.sprite, b.collisionPos, 300f, MageFX.ARCANE, new Callback() {
			@Override
			public void call(){
				Char ch = Actor.findChar( b.collisionPos );
				//성좌의 탑: 매직 미사일이 닿은 자리에도 별이 뜸
				if (!echo && School.of( hero ) == School.STAR) Constellation.raise( hero, b.collisionPos );
				if (foe( ch )){
					MageFX.play( FxSheet.A_HIT, ch.sprite.center() );
					Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 1, Random.Float( 0.87f, 1.15f ) );
					boolean alive = hurt( hero, ch, MageSpell.MISSILE, echo ? 0.5f : 1f );
					//겹친 마탄
					if (alive && !echo && Random.Float() < MagusTalents.echoChance( hero )){
						missile( hero, ch.pos, true );
						return;
					}
				} else {
					new SheetFX( FxSheet.A_HIT ).at( MageFX.middle( b.collisionPos ) ).show();
					Dungeon.level.pressCell( b.collisionPos );
				}
				done( hero );
			}
		} );
	}

	private static void slash( final Hero hero, final int cell ){
		final Char main = Actor.findChar( cell );
		PointF at = MageFX.middle( cell );
		new SheetFX( FxSheet.A_SLASH ).at( at ).turn( SheetFX.angle( hero.sprite.center(), at ) ).then( 0.12f, new Callback() {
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
		} ).show();
	}

	private static void armor( Hero hero ){
		Buff.affect( hero, ManaArmor.class );
		BuffIndicator.refreshHero();
		shield( hero, MagusTalents.armorShield( hero ) );
		body( hero, FxSheet.A_ARMOR );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.8f, 1.3f );
		done( hero );
	}

	private static void blink( Hero hero, int cell ){
		Mana.of( hero ).blinkCd = blinkCooldown( hero );
		final int left = hero.pos;
		MageFX.play( FxSheet.A_BLINK, hero.sprite.center() );
		ScrollOfTeleportation.appear( hero, cell );
		new SheetFX( FxSheet.A_BLINK ).at( MageFX.middle( cell ) ).delay( 0.06f ).show();
		Dungeon.level.occupyCell( hero );
		Dungeon.observe();
		GameScene.updateFog();
		//도약의 여파: 떠난 자리에 남은 마력이 터짐
		int wake = MagusTalents.blinkWake( hero );
		if (wake > 0){
			new SheetFX( FxSheet.A_WAKE ).at( MageFX.floor( left ) ).show();
			Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.5f, 1.6f );
			for (Char ch : foesIn( area( left, 1 ) )) if (hurt( hero, ch, MageSpell.MISSILE, 0.5f * wake )) push( ch, left, wake );
		}
		done( hero );
	}

	// ─────────────────────────────── 화염학파

	private static void fireball( final Hero hero, int cell ){
		final Ballistica b = new Ballistica( hero.pos, cell, Ballistica.MAGIC_BOLT );
		MageFX.fly( FxSheet.F_BOLT, hero.sprite, b.collisionPos, 240f, 0xFF9A3C, new Callback() {
			@Override
			public void call(){
				int at = b.collisionPos;
				MageFX.play( FxSheet.F_BURST, at );
				for (int c : area( at, 1 )) CellEmitter.get( c ).burst( FlameParticle.FACTORY, 3 );
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f, 1.2f );
				for (int c : area( at, 1 )) if (Dungeon.level.flamable[c]) GameScene.add( Blob.seed( c, 2, com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Fire.class ) );
				for (Char ch : foesIn( area( at, 1 ) )) if (hurt( hero, ch, MageSpell.FIREBALL, ch.pos == at ? 1f : 0.6f )) burn( ch );
				done( hero );
			}
		} );
	}

	private static void breath( final Hero hero, int cell ){
		final ConeAOE cone = cone( hero, cell, 4, 60, FxSheet.F_BREATH, FxSheet.F_BREATHS );
		MageFX.after( hero.sprite, 0.2f, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.BURNING, 1f, 1f );
				for (int c : cone.cells) if (Dungeon.level.flamable[c]) GameScene.add( Blob.seed( c, 2, com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Fire.class ) );
				for (Char ch : foesIn( cone.cells )) if (hurt( hero, ch, MageSpell.FLAME_BREATH, 1f )) burn( ch );
				done( hero );
			}
		} );
	}

	//부채꼴로 퍼지는 마법: 가까이서 벽에 막히면 짧은 그림
	static ConeAOE cone( Hero hero, int cell, int dist, int degrees, FxSheet far, FxSheet near ){
		Ballistica b = new Ballistica( hero.pos, cell, Ballistica.WONT_STOP );
		ConeAOE cone = new ConeAOE( b, dist, degrees, Ballistica.STOP_SOLID );
		cone.cells.remove( hero.pos );
		int reach = 1;
		for (int c : cone.cells) reach = Math.max( reach, Dungeon.level.distance( hero.pos, c ) );
		new SheetFX( reach * 2 > dist ? far : near ).at( hero.sprite.center() ).turn( SheetFX.angle( hero.sprite.center(), MageFX.middle( cell ) ) ).show();
		return cone;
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
		for (int c : cells){
			GameScene.add( Blob.seed( c, 8, FlameWall.class ) );
			new SheetFX( FxSheet.F_WALL ).at( MageFX.floor( c ) ).delay( 0.06f * Dungeon.level.distance( cell, c ) ).show();
		}
		((FlameWall) Dungeon.level.blobs.get( FlameWall.class )).power = lvl( hero );
		Sample.INSTANCE.play( Assets.Sounds.BURNING );
		done( hero );
	}

	// ─────────────────────────────── 빙결학파

	private static void iceLance( final Hero hero, int cell ){
		final Ballistica b = new Ballistica( hero.pos, cell, Ballistica.MAGIC_BOLT );
		MageFX.fly( FxSheet.I_BOLT, hero.sprite, b.collisionPos, 330f, 0xB8E8FF, new Callback() {
			@Override
			public void call(){
				Char ch = Actor.findChar( b.collisionPos );
				MageFX.play( FxSheet.I_HIT, b.collisionPos );
				CellEmitter.center( b.collisionPos ).burst( SnowParticle.FACTORY, 4 );
				if (foe( ch )){
					Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.7f, 1.3f );
					if (hurt( hero, ch, MageSpell.ICE_LANCE, 1f )) chill( ch, 4f );
				} else Dungeon.level.pressCell( b.collisionPos );
				done( hero );
			}
		} );
	}

	//서리가 바닥을 타고 번지고, 얼음 가시가 안쪽부터 차례로 솟음 (12-26 2판)
	private static void frostNova( final Hero hero ){
		final ArrayList<Integer> cells = area( hero.pos, 2 );
		final FxSheet[] spikes = { FxSheet.I_SPIKE_A, FxSheet.I_SPIKE_B, FxSheet.I_SPIKE_C };
		new SheetFX( FxSheet.I_NOVA ).at( MageFX.floor( hero.pos ) ).lay();
		for (int c : cells){
			int w = Dungeon.level.width(), dx = c % w - hero.pos % w, dy = c / w - hero.pos / w, ring = Math.max( Math.abs( dx ), Math.abs( dy ) );
			//네 귀퉁이는 비우고, 적이 없는 자리는 드문드문
			if (c == hero.pos || !Dungeon.level.heroFOV[c] || dx * dx + dy * dy > 6) continue;
			CellEmitter.get( c ).burst( SnowParticle.FACTORY, 1 );
			if (!foe( Actor.findChar( c ) ) && Random.Int( 10 ) < 4) continue;
			PointF at = MageFX.floor( c );
			at.offset( Random.Float( -2, 2 ), Random.Float( 3, 6 ) );
			SheetFX s = new SheetFX( spikes[Random.Int( 3 )] );
			s.flipHorizontal = Random.Int( 2 ) == 0;
			s.at( at ).pace( ring == 1 ? 1.7f : 1.15f ).delay( 0.02f + 0.2f * (ring - 1) + Random.Float( 0.05f ) ).show();
		}
		Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.8f, 0.7f );
		Sample.INSTANCE.playDelayed( Assets.Sounds.SHATTER, 0.2f, 0.8f, 1.1f );
		MageFX.after( hero.sprite, 0.22f, new Callback() {
			@Override
			public void call(){
				for (Char ch : foesIn( cells )) if (hurt( hero, ch, MageSpell.FROST_NOVA, 1f )){
					chill( ch, 5f );
					if (Dungeon.level.adjacent( hero.pos, ch.pos )) Buff.prolong( ch, Roots.class, 2f );
				}
				done( hero );
			}
		} );
	}

	private static void freeze( final Hero hero, final int cell ){
		final Char ch = Actor.findChar( cell );
		MageFX.play( FxSheet.I_FREEZE, MageFX.floor( cell ) );
		Sample.INSTANCE.play( Assets.Sounds.SHATTER, 1f, 0.7f );
		MageFX.after( hero.sprite, 0.2f, new Callback() {
			@Override
			public void call(){
				if (foe( ch ) && hurt( hero, ch, MageSpell.FREEZE, 1f )){
					//얼지 않는 적(보스 등)은 긴 한기
					if (Char.hasProp( ch, Char.Property.BOSS ) || Char.hasProp( ch, Char.Property.MINIBOSS ) || ch.isImmune( Frost.class )) chill( ch, 10f );
					else Buff.affect( ch, Frost.class, 5f );
				}
				done( hero );
			}
		} );
	}

	private static void blizzard( Hero hero, int cell ){
		for (int c : area( cell, 2 )) GameScene.add( Blob.seed( c, 6, SnowStorm.class ) );
		((SnowStorm) Dungeon.level.blobs.get( SnowStorm.class )).power = lvl( hero );
		new SheetFX( FxSheet.CIRCLEL_ICE ).at( MageFX.floor( cell ) ).fade( 0.4f ).lay();
		new SheetFX( FxSheet.I_STORM ).at( MageFX.floor( cell ) ).show();
		Sample.INSTANCE.play( Assets.Sounds.GAS, 1f, 1.4f );
		done( hero );
	}

	// ─────────────────────────────── 뇌전학파

	private static void chain( final Hero hero, int cell ){
		Char at = Actor.findChar( cell );
		final ArrayList<Char> hit = new ArrayList<>();
		PointF from = hero.sprite.center();
		while (at != null && hit.size() < 3){
			hit.add( at );
			MageFX.zap( from, at.sprite.center() );
			from = at.sprite.center();
			Char next = null;
			for (Char o : visibleFoes( hero )){
				if (hit.contains( o ) || Dungeon.level.distance( at.pos, o.pos ) > 3) continue;
				if (new Ballistica( at.pos, o.pos, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID ).collisionPos != o.pos) continue;
				if (next == null || Dungeon.level.distance( at.pos, o.pos ) < Dungeon.level.distance( at.pos, next.pos )) next = o;
			}
			at = next;
		}
		Sample.INSTANCE.play( Assets.Sounds.LIGHTNING );
		float m = 1f;
		for (Char ch : hit){
			shock( ch );
			hurt( hero, ch, MageSpell.CHAIN, m );
			m -= 0.25f;
		}
		done( hero );
	}

	//전격 구체: 매 턴 가까운 적 쪽으로 한 타일씩 떠가며 둘레의 적을 감전시킴 (12-26, 뇌격 이동을 바꿈)
	private static void stormOrb( final Hero hero, int cell ){
		final StormOrb orb = Buff.append( hero, StormOrb.class );
		orb.set( cell );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.7f, 1.7f );
		MageFX.after( hero.sprite, 0.2f, new Callback() {
			@Override
			public void call(){
				orb.shockAround( hero );
				done( hero );
			}
		} );
	}

	public static class StormOrb extends Buff {
		public static final int TURNS = 5, SEEK = 6;
		{ type = buffType.POSITIVE; }

		private int cell, left, depth, branch;
		private MageFX.Drift ball;

		void set( int cell ){
			this.cell = cell;
			left = TURNS - 1;                 //첫 턴은 쓰자마자
			depth = Dungeon.depth;
			branch = Dungeon.branch;
			postpone( 1f );
			fx( false );
			fx( true );
		}

		private boolean here(){ return depth == Dungeon.depth && branch == Dungeon.branch && cell > 0 && cell < Dungeon.level.length(); }

		@Override
		public boolean act(){
			if (!here() || left <= 0){
				detach();
				return true;
			}
			Hero hero = (Hero) target;
			Char near = null;
			for (Mob m : Dungeon.level.mobs){
				if (!foe( m ) || Char.hasProp( m, Char.Property.OBJECT ) || Dungeon.level.distance( cell, m.pos ) > SEEK) continue;
				if (new Ballistica( cell, m.pos, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID ).collisionPos != m.pos && m.pos != cell) continue;
				if (near == null || Dungeon.level.distance( cell, m.pos ) < Dungeon.level.distance( cell, near.pos )) near = m;
			}
			if (near != null && near.pos != cell){
				cell = new Ballistica( cell, near.pos, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID ).path.get( 1 );
				if (ball != null) ball.to( MageFX.middle( cell ) );
			}
			shockAround( hero );
			if (--left <= 0) detach();
			spend( TICK );
			return true;
		}

		void shockAround( Hero hero ){
			ArrayList<Char> hit = foesIn( area( cell, 1 ) );
			boolean seen = Dungeon.level.heroFOV[cell];
			for (Char ch : hit){
				if (seen && ch.sprite != null){
					MageFX.zap( MageFX.middle( cell ), ch.sprite.center() );
					CellEmitter.center( ch.pos ).burst( SparkParticle.FACTORY, 3 );
				}
				hurt( hero, ch, MageSpell.STORM_ORB, 1f );
			}
			if (seen && !hit.isEmpty()) Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.6f, 1.4f );
		}

		@Override public int icon(){ return BuffIndicator.STORM_ORB; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 1f, 0.86f, 0.3f ); }
		@Override public String iconTextDisplay(){ return Integer.toString( left ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (TURNS - left) / (float) TURNS ); }
		@Override public String desc(){
			int l = lvl( (Hero) target );
			return Messages.get( this, "desc", MageSpell.STORM_ORB.min( l ), MageSpell.STORM_ORB.max( l ), left );
		}
		@Override public void fx( boolean on ){
			if (on && (ball == null || ball.parent == null) && here()) ball = MageFX.Drift.at( FxSheet.S_ORB, cell );
			else if (!on && ball != null){ ball.end(); ball = null; }
		}
		private static final String CELL = "cell", LEFT = "left", DEPTH = "depth", BRANCH = "branch";
		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( CELL, cell ); b.put( LEFT, left ); b.put( DEPTH, depth ); b.put( BRANCH, branch ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); cell = b.getInt( CELL ); left = b.getInt( LEFT ); depth = b.getInt( DEPTH ); branch = b.getInt( BRANCH ); }
	}

	private static void judgment( final Hero hero ){
		final ArrayList<Char> foes = visibleFoes( hero );
		int n = 0;
		for (Char ch : foes) new SheetFX( FxSheet.S_STRIKE ).at( MageFX.floor( ch.pos ) ).delay( 0.12f + 0.05f * (n++ % 5) ).show();
		MageFX.after( hero.sprite, 0.16f, new Callback() {
			@Override
			public void call(){
				GameScene.flash( 0x28FFFFC0 );
				Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 1f, 0.8f );
				PixelScene.shake( 2, 0.4f );
				for (Char ch : foes) if (hurt( hero, ch, MageSpell.JUDGMENT, 1f ) && !Char.hasProp( ch, Char.Property.BOSS )) Buff.prolong( ch, Paralysis.class, 1f );
				done( hero );
			}
		} );
	}

	static void shock( Char ch ){
		if (ch.sprite == null) return;
		MageFX.play( FxSheet.S_HIT, ch.sprite.center() );
		CellEmitter.center( ch.pos ).burst( SparkParticle.FACTORY, 4 );
	}

	//정전기 장막: 근접해서 때린 적이 감전됨
	public static class StaticVeil extends FlavourBuff {
		public static final float DURATION = 12f;
		{ type = buffType.POSITIVE; announced = true; }

		@Override public int icon(){ return BuffIndicator.IMBUE; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 1f, 0.95f, 0.35f ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (DURATION - visualcooldown()) / DURATION ); }
		private SheetFX aura;
		@Override public void fx( boolean on ){
			if (on && (aura == null || aura.parent == null)) aura = new SheetFX( FxSheet.S_AURA ).on( target.sprite, 0, 0 ).loop().fade( 0.75f ).show();
			else if (!on && aura != null){ aura.killAndErase(); aura = null; }
		}
		@Override public String desc(){
			int l = lvl( (Hero) target );
			return Messages.get( this, "desc", MageSpell.STATIC_VEIL.min( l ), MageSpell.STATIC_VEIL.max( l ), dispTurns() );
		}
	}

	public static void onHeroDefended( Hero hero, Char enemy ){
		MageArts.onHeroDefended( hero, enemy );
		if (hero.buff( StaticVeil.class ) == null || !foe( enemy ) || !Dungeon.level.adjacent( hero.pos, enemy.pos )) return;
		if (hero.sprite != null && enemy.sprite != null && hero.sprite.parent != null) MageFX.zap( hero.sprite.center(), enemy.sprite.center() );
		if (enemy.sprite != null) shock( enemy );
		Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.6f, 1.4f );
		if (hurt( hero, enemy, MageSpell.STATIC_VEIL, 1f ) && Random.Int( 4 ) == 0 && !Char.hasProp( enemy, Char.Property.BOSS )) Buff.prolong( enemy, Paralysis.class, 1f );
	}

	// ─────────────────────────────── 대지학파

	private static void boulder( final Hero hero, int cell ){
		final Ballistica b = new Ballistica( hero.pos, cell, Ballistica.MAGIC_BOLT );
		MageFX.fly( FxSheet.E_BOLT, hero.sprite, b.collisionPos, 230f, 0xC09A60, new Callback() {
			@Override
			public void call(){
				Char ch = Actor.findChar( b.collisionPos );
				MageFX.play( FxSheet.E_HIT, b.collisionPos );
				CellEmitter.center( b.collisionPos ).burst( Speck.factory( Speck.ROCK ), 3 );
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

	private static void grasp( final Hero hero, int cell ){
		final ArrayList<Integer> cells = area( cell, 1 );
		MageFX.circle( cell, School.EARTH );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.8f, 1f );
		final ArrayList<Char> hit = foesIn( cells );
		for (int c : cells){
			Char ch = Actor.findChar( c );
			if (hit.contains( ch )) new SheetFX( FxSheet.E_GRASP ).at( MageFX.floor( c ) ).delay( 0.1f ).show();
			else if (Dungeon.level.heroFOV[c]) CellEmitter.bottom( c ).burst( EarthParticle.FACTORY, 3 );
		}
		MageFX.after( hero.sprite, 0.22f, new Callback() {
			@Override
			public void call(){
				for (Char ch : hit) if (hurt( hero, ch, MageSpell.EARTH_GRASP, 1f )) Buff.prolong( ch, Roots.class, 4f );
				done( hero );
			}
		} );
	}

	private static void quake( final Hero hero ){
		final ArrayList<Integer> cells = area( hero.pos, MageSpell.EARTHQUAKE.range );
		new SheetFX( FxSheet.E_QUAKE ).at( MageFX.floor( hero.pos ) ).lay();
		PixelScene.shake( 4, 0.7f );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS );
		MageFX.after( hero.sprite, 0.18f, new Callback() {
			@Override
			public void call(){
				for (Char ch : foesIn( cells )){
					new SheetFX( FxSheet.E_HIT ).at( MageFX.floor( ch.pos ) ).show();
					if (hurt( hero, ch, MageSpell.EARTHQUAKE, 1f )) Buff.prolong( ch, Cripple.class, 6f );
				}
				done( hero );
			}
		} );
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
		MageFX.fly( FxSheet.T_BOLT, hero.sprite, to.pos, 340f, 0xD0DCEC, new Callback() {
			@Override
			public void call(){
				MageFX.play( FxSheet.T_HIT, to.pos );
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
		dmg = MageBattle.reduceDamage( hero, dmg );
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
			if (any){
				new SheetFX( FxSheet.T_RINGCUT ).on( hero.sprite, 0, 0 ).show();
				Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.7f, 1.3f );
			}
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
			if (on) orbit = MageFX.Orbit.on( target.sprite, FxSheet.T_ORBIT, 3, 15, 9, 0, 5f, true );
			else if (orbit != null){ orbit.killAndErase(); orbit = null; }
		}
		@Override public void storeInBundle( Bundle bundle ){ super.storeInBundle( bundle ); bundle.put( "left", left ); }
		@Override public void restoreFromBundle( Bundle bundle ){ super.restoreFromBundle( bundle ); left = bundle.getInt( "left" ); }
	}

	private static void swordRain( final Hero hero, final int cell ){
		final ArrayList<Integer> cells = area( cell, 2 );
		new SheetFX( FxSheet.CIRCLEL_STEEL ).at( MageFX.floor( cell ) ).fade( 0.5f ).lay();
		int n = 0;
		for (int c : cells){
			final PointF at = MageFX.floor( c );
			at.offset( Random.Float( -3, 3 ), Random.Float( -2, 3 ) );
			MageFX.fall( FxSheet.T_FALL, at, 0.12f + 0.03f * (n++ * 7 % 11), 0.13f, 70, 0, 0.28f, new Callback() {
				@Override
				public void call(){ MageFX.play( FxSheet.T_LAND, at ); }
			} );
		}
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

	// ─────────────────────────────── 폭풍학파 (코드 이름은 WIND)

	private static void windBlade( final Hero hero, int cell ){
		final Ballistica b = new Ballistica( hero.pos, cell, Ballistica.STOP_SOLID );
		final int dist = Math.max( 1, Math.min( b.dist, MageSpell.WIND_BLADE.range ) );
		final int end = b.path.get( Math.min( dist, b.path.size() - 1 ) );
		MageFX.fly( FxSheet.W_BOLT, hero.sprite, end, 290f, 0xC8E4DC, new Callback() {
			@Override
			public void call(){
				ArrayList<Integer> cells = new ArrayList<>( b.subPath( 1, Math.min( dist, b.path.size() - 1 ) ) );
				Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.9f, 1.4f );
				for (Char ch : foesIn( cells )){
					MageFX.play( FxSheet.W_HIT, ch.sprite.center() );
					hurt( hero, ch, MageSpell.WIND_BLADE, 1f );
				}
				done( hero );
			}
		} );
	}

	private static void gust( final Hero hero, int cell ){
		final ConeAOE cone = cone( hero, cell, 3, 90, FxSheet.W_GUST, FxSheet.W_GUSTS );
		MageFX.after( hero.sprite, 0.18f, new Callback() {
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
		body( hero, FxSheet.W_WALK );
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 1.3f );
		done( hero );
	}

	private static void typhoon( final Hero hero, final int cell ){
		final ArrayList<Integer> cells = area( cell, 3 );
		//바닥을 훑는 소용돌이 위로 회오리 기둥이 솟음
		new SheetFX( FxSheet.W_TYPHOON ).at( MageFX.floor( cell ) ).lay();
		new SheetFX( FxSheet.W_TORNADO ).at( MageFX.floor( cell ) ).show();
		PixelScene.shake( 1, 0.8f );
		Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.5f );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.5f, 0.6f );
		MageFX.after( hero.sprite, 0.34f, new Callback() {
			@Override
			public void call(){
				//가까운 적부터 가운데로 끌려옴
				ArrayList<Char> hit = foesIn( cells );
				for (Char ch : hit){
					if (!hurt( hero, ch, MageSpell.TYPHOON, 1f )) continue;
					Buff.prolong( ch, Vertigo.class, 3f );
					if (ch.pos != cell && !Char.hasProp( ch, Char.Property.IMMOVABLE )) WandOfBlastWave.throwChar( ch, new Ballistica( ch.pos, cell, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID ), Math.min( 2, Dungeon.level.distance( ch.pos, cell ) ), false, false, PUSH );
				}
				done( hero );
			}
		} );
	}

	// ─────────────────────────────── 성좌의 탑 (12-26 2판: 바닥에 띄운 별로 별자리를 그림)

	//떠 있는 별들. 오래된 것부터 차례로 들어 있음
	public static class Constellation extends Buff {
		public static final int MAX = 5, LIFE = 20;
		{ type = buffType.POSITIVE; }

		private final ArrayList<Integer> cells = new ArrayList<>(), life = new ArrayList<>();
		private int depth, branch;
		private MageFX.Sky sky;

		private boolean here(){ return depth == Dungeon.depth && branch == Dungeon.branch; }

		//이 층에 떠 있는 별의 자리
		public static ArrayList<Integer> of( Hero hero ){
			Constellation c = hero == null ? null : hero.buff( Constellation.class );
			return c == null || !c.here() ? new ArrayList<Integer>() : new ArrayList<>( c.cells );
		}

		public static void raise( Hero hero, int cell ){
			if (Dungeon.level.solid[cell]) return;
			Constellation c = Buff.affect( hero, Constellation.class );
			if (!c.here()){
				c.cells.clear();
				c.life.clear();
			}
			c.depth = Dungeon.depth;
			c.branch = Dungeon.branch;
			int i = c.cells.indexOf( cell );
			if (i >= 0){
				c.cells.remove( i );
				c.life.remove( i );
			} else if (c.cells.size() >= MAX){
				c.cells.remove( 0 );
				c.life.remove( 0 );
			}
			c.cells.add( cell );
			c.life.add( LIFE );
			c.redraw();
			BuffIndicator.refreshHero();
		}

		public static void clear( Hero hero ){ Buff.detach( hero, Constellation.class ); }

		//별이 튕겨 나가 놓일 가까운 빈 바닥: 두 타일 떨어진 곳부터, 되도록 영웅에게 보이는 곳 (없으면 -1)
		static int aside( Hero hero, int from ){
			final int w = Dungeon.level.width();
			ArrayList<Integer> stars = of( hero ), near = new ArrayList<>();
			for (int seen = 1; seen >= 0; seen--) for (int d : new int[]{ 2, 1, 3 }){
				near.clear();
				for (int y = -d; y <= d; y++) for (int x = -d; x <= d; x++){
					if (Math.max( Math.abs( x ), Math.abs( y ) ) != d) continue;
					int cx = from % w + x, cy = from / w + y, c = cx + cy * w;
					if (cx < 1 || cy < 1 || cx > w - 2 || cy > Dungeon.level.height() - 2) continue;
					if (Dungeon.level.solid[c] || Dungeon.level.pit[c] || stars.contains( c ) || Actor.findChar( c ) != null) continue;
					if (seen == 1 && !Dungeon.level.heroFOV[c]) continue;
					if (new Ballistica( from, c, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID ).collisionPos == c) near.add( c );
				}
				if (!near.isEmpty()) return Random.element( near );
			}
			return -1;
		}

		private void redraw(){
			//다른 층에 다녀오면 예전 화면의 밤하늘은 이미 지워져 있음
			if (sky != null && sky.gone()) sky = null;
			if (sky == null) fx( true );
			else sky.set( cells, edges( cells ) );
		}

		@Override
		public boolean act(){
			if (!here()) detach();
			else {
				boolean gone = false;
				for (int i = life.size() - 1; i >= 0; i--){
					life.set( i, life.get( i ) - 1 );
					if (life.get( i ) <= 0){
						life.remove( i );
						cells.remove( i );
						gone = true;
					}
				}
				if (cells.isEmpty()) detach();
				else if (gone) redraw();
			}
			spend( TICK );
			return true;
		}

		//별을 가운데에서 본 방향 차례로 늘어놓음: 선이 서로 엇갈리지 않는 별자리
		static ArrayList<Integer> round( ArrayList<Integer> stars ){
			final int w = Dungeon.level.width();
			float x = 0, y = 0;
			for (int c : stars){ x += c % w; y += c / w; }
			final float mx = x / stars.size(), my = y / stars.size();
			ArrayList<Integer> o = new ArrayList<>( stars );
			java.util.Collections.sort( o, new java.util.Comparator<Integer>() {
				@Override
				public int compare( Integer a, Integer b ){ return Double.compare( Math.atan2( a / w - my, a % w - mx ), Math.atan2( b / w - my, b % w - mx ) ); }
			} );
			return o;
		}

		//이어지는 별의 짝 (둘이면 한 줄, 셋부터 닫힌 별자리)
		public static ArrayList<int[]> edges( ArrayList<Integer> stars ){
			ArrayList<int[]> e = new ArrayList<>();
			if (stars.size() < 2) return e;
			ArrayList<Integer> o = round( stars );
			for (int i = 0; i < o.size(); i++) if (i + 1 < o.size() || o.size() > 2) e.add( new int[]{ o.get( i ), o.get( (i + 1) % o.size() ) } );
			return e;
		}

		//별자리 안쪽인지
		static boolean inside( ArrayList<Integer> stars, int cell ){
			if (stars.size() < 3) return false;
			int w = Dungeon.level.width(), px = cell % w, py = cell / w;
			boolean in = false;
			for (int[] e : edges( stars )){
				int ax = e[0] % w, ay = e[0] / w, bx = e[1] % w, by = e[1] / w;
				if ((ay > py) != (by > py) && px < (bx - ax) * (py - ay) / (float) (by - ay) + ax) in = !in;
			}
			return in;
		}

		@Override public int icon(){ return cells.isEmpty() ? BuffIndicator.NONE : BuffIndicator.STARS; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( 1f, 0.88f, 0.5f ); }
		@Override public String iconTextDisplay(){ return Integer.toString( cells.size() ); }
		@Override public String desc(){
			String left = "";
			for (int l : life) left += (left.isEmpty() ? "" : ", ") + l;
			return Messages.get( this, "desc", cells.size(), MAX, left );
		}
		@Override public void fx( boolean on ){
			if (sky != null && sky.gone()) sky = null;
			if (on && sky == null && here() && !cells.isEmpty()){
				sky = MageFX.Sky.open();
				sky.set( cells, edges( cells ) );
			} else if (!on && sky != null){
				sky.close();
				sky = null;
			}
		}
		private static int[] pack( ArrayList<Integer> l ){
			int[] a = new int[l.size()];
			for (int i = 0; i < a.length; i++) a[i] = l.get( i );
			return a;
		}
		private static final String CELLS = "cells", LIVES = "lives", DEPTH = "depth", BRANCH = "branch";
		@Override public void storeInBundle( Bundle b ){
			super.storeInBundle( b );
			b.put( CELLS, pack( cells ) );
			b.put( LIVES, pack( life ) );
			b.put( DEPTH, depth );
			b.put( BRANCH, branch );
		}
		@Override public void restoreFromBundle( Bundle b ){
			super.restoreFromBundle( b );
			for (int c : b.getIntArray( CELLS )) cells.add( c );
			for (int l : b.getIntArray( LIVES )) life.add( l );
			depth = b.getInt( DEPTH );
			branch = b.getInt( BRANCH );
		}
	}

	//별똥별: 빈 자리에도 떨어뜨릴 수 있고, 떨어진 자리에 별이 남음. 이미 별이 뜬 자리면 그 별은 새로 빛나고, 떨어진 별은 가까운 빈 자리로 튕겨 나가 놓임 (12-27, 사용자 요청)
	private static void starfall( final Hero hero, final int cell ){
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.6f, 1.8f );
		final PointF at = MageFX.middle( cell );
		MageFX.fall( FxSheet.C_STAR, at, 0.08f, 0.2f, 96, 30, 0, new Callback() {
			@Override
			public void call(){
				MageFX.play( FxSheet.C_HIT, at );
				Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 1f, 1.3f );
				Char ch = Actor.findChar( cell );
				if (foe( ch )) hurt( hero, ch, MageSpell.STARFALL, 1f );
				final int aside = Constellation.of( hero ).contains( cell ) ? Constellation.aside( hero, cell ) : -1;
				Constellation.raise( hero, cell );
				if (aside == -1){
					done( hero );
					return;
				}
				MageFX.hop( FxSheet.C_SKY, 13, cell, aside, 18, 0.36f, School.STAR.color, new Callback() {
					@Override
					public void call(){
						MageFX.play( FxSheet.C_GLINT, MageFX.floor( aside ) );
						Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 0.5f, 1.8f );
						Constellation.raise( hero, aside );
						done( hero );
					}
				} );
			}
		} );
	}

	//성좌 연결: 별을 이은 선 위의 적과, 별이 셋 이상이면 별자리 안쪽의 적까지. 별이 뜬 자리의 적은 더 아픔
	private static void starLink( final Hero hero ){
		final ArrayList<Integer> stars = Constellation.of( hero );
		final HashSet<Integer> on = new HashSet<>(), in = new HashSet<>();
		int k = 0;
		for (int[] e : Constellation.edges( stars )){
			MageFX.streak( FxSheet.C_BEAM, MageFX.floor( e[0] ), MageFX.floor( e[1] ), 8, 0.05f * k++, 0.008f );
			if (e[0] != e[1]){
				Ballistica line = new Ballistica( e[0], e[1], Ballistica.STOP_TARGET );
				on.addAll( line.subPath( 0, line.dist ) );
			}
		}
		for (int c = 0; c < Dungeon.level.length(); c++) if (!on.contains( c ) && !Dungeon.level.solid[c] && Constellation.inside( stars, c )){
			in.add( c );
			if (Dungeon.level.heroFOV[c] && Random.Int( 5 ) < 3) new SheetFX( FxSheet.C_GLINT ).at( MageFX.floor( c ) ).delay( 0.12f + Random.Float( 0.2f ) ).lay();
		}
		Sample.INSTANCE.play( Assets.Sounds.RAY, 1f, 1.4f );
		MageFX.after( hero.sprite, 0.26f, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 1f, 1.5f );
				ArrayList<Char> hit = foesIn( on );
				for (Char ch : foesIn( in )) if (!hit.contains( ch )) hit.add( ch );
				for (Char ch : hit){
					if (Dungeon.level.heroFOV[ch.pos]) new SheetFX( FxSheet.C_GLINT ).at( ch.sprite.center() ).show();
					boolean inner = in.contains( ch.pos );
					if (hurt( hero, ch, MageSpell.STAR_LINK, stars.contains( ch.pos ) ? 1.5f : 1f ) && inner) Buff.prolong( ch, Roots.class, 2f );
				}
				done( hero );
			}
		} );
	}

	//별빛 장막: 별을 모두 거두어 방어막으로
	private static void starVeil( final Hero hero ){
		ArrayList<Integer> stars = Constellation.of( hero );
		Constellation.clear( hero );
		for (int c : stars) MageFX.fly( FxSheet.C_SHOT, MageFX.floor( c ), hero.sprite.center(), 260f, School.STAR.color, null );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.8f, 1.5f );
		final int amount = stars.size() * starVeil( lvl( hero ) );
		MageFX.after( hero.sprite, 0.25f, new Callback() {
			@Override
			public void call(){
				body( hero, FxSheet.C_VEIL );
				shield( hero, amount );
				done( hero );
			}
		} );
	}

	//초신성: 떠 있는 별을 모두 터뜨림. 겹친 자리에서는 한 번 더 맞을 때마다 40%
	private static void supernova( final Hero hero ){
		final ArrayList<Integer> stars = Constellation.of( hero );
		int k = 0;
		for (int c : stars) if (Dungeon.level.heroFOV[c]) new SheetFX( FxSheet.C_NOVA ).at( MageFX.floor( c ) ).delay( 0.05f * k++ ).show();
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 1.4f );
		MageFX.after( hero.sprite, 0.26f, new Callback() {
			@Override
			public void call(){
				PixelScene.shake( 2 + stars.size() / 2, 0.45f );
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 1f, 1.4f );
				ArrayList<Char> hit = new ArrayList<>();
				java.util.HashMap<Char, Integer> times = new java.util.HashMap<>();
				for (int c : stars) for (Char ch : foesIn( area( c, 1 ) )){
					if (!hit.contains( ch )) hit.add( ch );
					times.put( ch, times.containsKey( ch ) ? times.get( ch ) + 1 : 1 );
				}
				for (Char ch : hit) if (hurt( hero, ch, MageSpell.SUPERNOVA, 1f + 0.4f * (times.get( ch ) - 1) )) Buff.prolong( ch, Blindness.class, 3f );
				Constellation.clear( hero );
				done( hero );
			}
		} );
	}

	// ─────────────────────────────── 월식 결사 (12-26, 모래시계 결사를 바꿈: 암흑)

	//걸려 있는 해로운 효과의 수 (셋까지)
	public static int curses( Char ch ){
		int n = 0;
		for (Buff b : ch.buffs()) if (b.type == Buff.buffType.NEGATIVE && b.icon() != BuffIndicator.NONE) n++;
		return Math.min( 3, n );
	}

	private static void shadeHand( final Hero hero, final int cell ){
		final Char ch = Actor.findChar( cell );
		new SheetFX( FxSheet.D_HAND ).at( MageFX.floor( cell ) ).show();
		Sample.INSTANCE.play( Assets.Sounds.CURSED, 0.8f, 1.2f );
		MageFX.after( hero.sprite, 0.26f, new Callback() {
			@Override
			public void call(){
				Sample.INSTANCE.play( Assets.Sounds.HIT_CRUSH, 0.8f, 0.8f );
				if (foe( ch ) && hurt( hero, ch, MageSpell.SHADE_HAND, 1f )){
					Buff.prolong( ch, Weakness.class, 4f );
					Buff.prolong( ch, Cripple.class, 2f );
				}
				done( hero );
			}
		} );
	}

	//생명 흡수: 입힌 피해의 일부만큼 회복
	private static void lifeDrain( final Hero hero, int cell ){
		final Char ch = Actor.findChar( cell );
		if (ch == null){ done( hero ); return; }
		final PointF from = ch.sprite.center(), to = hero.sprite.center();
		MageFX.streak( FxSheet.D_SIPHON, from, to, 6, 0, 0.012f );
		Sample.INSTANCE.play( Assets.Sounds.RAY, 0.8f, 0.6f );
		MageFX.after( hero.sprite, 0.14f, new Callback() {
			@Override
			public void call(){
				MageFX.play( FxSheet.D_HIT, ch.sprite.center() );
				int before = ch.HP;
				hurt( hero, ch, MageSpell.LIFE_DRAIN, 1f );
				final int heal = Math.min( hero.HT - hero.HP, Math.round( Math.max( 0, before - Math.max( 0, ch.HP ) ) * DRAIN ) );
				MageFX.fly( FxSheet.D_SOUL, from, to, 210f, School.ECLIPSE.color, new Callback() {
					@Override
					public void call(){
						body( hero, FxSheet.D_ABSORB );
						if (heal > 0){
							hero.HP += heal;
							hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
						}
						Sample.INSTANCE.play( Assets.Sounds.DRINK, 0.5f, 0.7f );
						done( hero );
					}
				} );
			}
		} );
	}

	public static final float DRAIN = 0.4f;

	//공포의 속삭임: 가까운 적이 겁에 질려 달아남. 보스는 대신 약화
	private static void whisper( final Hero hero ){
		final ArrayList<Integer> cells = area( hero.pos, MageSpell.DREAD_WHISPER.range );
		new SheetFX( FxSheet.D_WAIL ).at( MageFX.floor( hero.pos ) ).lay();
		Sample.INSTANCE.play( Assets.Sounds.GHOST, 1f, 0.7f );
		MageFX.after( hero.sprite, 0.3f, new Callback() {
			@Override
			public void call(){
				for (Char ch : foesIn( cells )){
					if (Dungeon.level.heroFOV[ch.pos]) new SheetFX( FxSheet.D_DREAD ).on( ch.sprite, 0, -ch.sprite.bodyHeight() / 2 + 2 ).show();
					if (Char.hasProp( ch, Char.Property.BOSS ) || ch.isImmune( Terror.class )) Buff.prolong( ch, Weakness.class, 6f );
					else Buff.affect( ch, Terror.class, 6f ).object = hero.id();
					Buff.prolong( ch, Vulnerable.class, 6f );
				}
				done( hero );
			}
		} );
	}

	private static void eclipse( final Hero hero, int cell ){
		final ArrayList<Integer> cells = area( cell, 2 );
		new SheetFX( FxSheet.D_ECLIPSE ).at( MageFX.floor( cell ) ).show();
		Sample.INSTANCE.play( Assets.Sounds.CURSED, 1f, 0.6f );
		MageFX.after( hero.sprite, 0.62f, new Callback() {
			@Override
			public void call(){
				PixelScene.shake( 3, 0.5f );
				Sample.INSTANCE.play( Assets.Sounds.BLAST, 1f, 0.6f );
				for (Char ch : foesIn( cells )){
					boolean alive = hurt( hero, ch, MageSpell.ECLIPSE, 1f );
					if (alive) Buff.prolong( ch, Blindness.class, 4f );
				}
				done( hero );
			}
		} );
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
						strike( ch, d, spell().school );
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
			emitter.pour( FlameParticle.FACTORY, 0.05f );   //칸마다 뿌려지므로 넓은 불바다에서 느려지지 않게
		}
	}

	public static class SnowStorm extends Field {
		@Override protected MageSpell spell(){ return MageSpell.BLIZZARD; }
		@Override protected void touch( Char ch ){ chill( ch, 3f ); }
		@Override public void use( BlobEmitter emitter ){
			super.use( emitter );
			emitter.pour( Speck.factory( Speck.BLIZZARD, true ), 0.7f );   //칸마다 뿌려지고 3초까지 남음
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
			new SheetFX( FxSheet.CIRCLEL_FIRE ).at( MageFX.floor( cell ) ).fade( 0.65f ).lay();
			Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 0.7f );
		}

		@Override
		public boolean act(){
			detach();
			if (depth != Dungeon.depth || branch != Dungeon.branch || !(target instanceof Hero)) return true;
			final Hero hero = (Hero) target;
			//보이지 않는 곳이면 그림 없이 바로
			if (!Dungeon.level.heroFOV[cell]){
				impact( hero );
				return true;
			}
			MageFX.fall( FxSheet.F_METEOR, MageFX.floor( cell ), 0, 0.24f, 110, 110, 0, new Callback() {
				@Override
				public void call(){
					MageFX.play( FxSheet.F_METEOR_HIT, MageFX.floor( cell ) );
					for (int c : area( cell, 2 )) CellEmitter.get( c ).burst( FlameParticle.FACTORY, 3 );
					impact( hero );
					next();
				}
			} );
			return false;
		}

		private void impact( Hero hero ){
			ArrayList<Integer> cells = area( cell, 2 );
			PixelScene.shake( 4, 0.6f );
			Sample.INSTANCE.play( Assets.Sounds.BLAST );
			for (int c : cells) if (Dungeon.level.flamable[c]) GameScene.add( Blob.seed( c, 2, com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Fire.class ) );
			for (Char ch : foesIn( cells )) if (hurt( hero, ch, MageSpell.METEOR, Dungeon.level.distance( cell, ch.pos ) <= 1 ? 1f : 0.7f )) burn( ch );
		}

		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "cell", cell ); b.put( "depth", depth ); b.put( "branch", branch ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); cell = b.getInt( "cell" ); depth = b.getInt( "depth" ); branch = b.getInt( "branch" ); }
	}
}
