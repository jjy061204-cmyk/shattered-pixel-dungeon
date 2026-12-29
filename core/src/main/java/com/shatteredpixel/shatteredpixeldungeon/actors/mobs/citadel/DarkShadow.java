/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 어두운 그림자 (12-26, 사용자 요청): 성문에서 '나를 위해'를 고르면 영웅의 발밑에서 떨어져 나오는 마지막 적. 영웅과 똑같이 생겼고(파멸처럼 검음),
 *  영웅의 고유 기술(직업·장비) + 전직 기술 + 갑옷 능력을 예고 공격으로 바꾸어 씀. 무릎을 꿇지 않고 그대로 스러짐
 *  서로 가만히 서서 주고받기만 하지 않도록(12-27, 사용자 요청): 멀리서 싸우는 그림자는 쏘는 사이에도 둘레를 맴돌고(roam), 영웅이 떨어진 곳 한자리에 머무르면
 *  등 뒤로 스며 나오며(UNDERFOOT), 멀리서 계속 맞으면 갈라져 사방에서 쏨(SPLIT). 이 둘은 배운 기술이 아니라서 known()에는 없음
 *  새 직업·전직·갑옷 능력을 만들면: Trick 한 줄 + of~ 셋 중 하나 + title + beats(이어지는 박자가 있으면) + play
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel;

import com.shatteredpixel.shatteredpixeldungeon.AnotherMode;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Berserk;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.Art;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.Style;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike.Way;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Combo;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MonkEnergy;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SparedGrace;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.StarEther;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.Ratmogrify;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.cleric.AscendedForm;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.cleric.PowerOfMany;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.cleric.Trinity;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.duelist.Challenge;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.duelist.ElementalStrike;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.duelist.Feint;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.elementalist.SpiritKingCall;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.elementalist.SpiritSurge;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.elementalist.SpiritVolley;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.FateCoin;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.huntress.NaturesPower;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.huntress.SpectralBlades;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.huntress.SpiritHawk;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.mage.ElementalBlast;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.mage.WarpBeacon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.mage.WildMagic;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.magicknight.EtherArmor;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.magicknight.EtherDeepen;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.magus.ManaRelease;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.rogue.DeathMark;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.rogue.ShadowClone;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.rogue.SmokeBomb;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.summoner.DimensionGate;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.summoner.ForcedPact;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.summoner.LegendCall;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer.BeastRide;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer.HuntCall;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer.Stampede;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.CrimsonCrown;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.HeartPierce;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.Lifeline;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.warrior.Endure;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.warrior.HeroicLeap;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.warrior.Shockwave;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.spells.GuidingLight;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.spells.Smite;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.spells.Sunray;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordArt;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordStyle;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.GreaterSpirit;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.PhantomRun;
import com.shatteredpixel.shatteredpixeldungeon.effects.SheetFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.VampireFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.VioletRingFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SmokeParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.BrokenDeck;
import com.shatteredpixel.shatteredpixeldungeon.items.BrokenSeal;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.AlchemistsToolkit;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.ChaliceOfBlood;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CloakOfShadows;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.EtherealChains;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GamblerDeck;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GuidingLantern;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.MasterThievesArmband;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.SandalsOfNature;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.TimekeepersHourglass;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.UnstableSpellbook;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.ForestWand;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfCorrosion;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfCorruption;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfDisintegration;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfFireblast;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfFrost;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfLightning;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfLivingEarth;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfPrismaticLight;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfRegrowth;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfTransfusion;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.TrumpDeck;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EtherClay;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MagesStaff;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.ThrowingKnife;
import com.shatteredpixel.shatteredpixeldungeon.levels.CitadelSquareLevel;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.DarkShadowSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.MissileSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.RatSprite;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.tweeners.AlphaTweener;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.HashSet;

public class DarkShadow extends Champion implements ChampionStrike.PhantomHost {

	{
		spriteClass = DarkShadowSprite.class;
		//멀리서 싸우는 직업은 낮게. 마도사는 마법이 강해서 낮추지 않음 (12-27, 사용자: 순식간에 잡힘)
		hp( far( Dungeon.hero ) && !AnotherMode.isMagus( Dungeon.hero ) ? 620 : 760 );
		defenseSkill = 26;
	}

	//갑옷 단계 (영웅과 같은 옷을 입고 나타남)
	public int tier = Dungeon.hero != null ? Dungeon.hero.tier() : 0;

	@Override
	protected boolean yields() { return false; }

	@Override
	public int damageRoll() { return Random.NormalIntRange( 24, 36 ); }

	//멀리서 싸우는 직업
	private static boolean far( Hero h ){
		if (h == null) return false;
		return h.heroClass == HeroClass.MAGE || h.heroClass == HeroClass.HUNTRESS || h.heroClass == HeroClass.ELEMENTALIST
				|| h.heroClass == HeroClass.TAMER || h.heroClass == HeroClass.GAMBLER;
	}

	@Override
	protected boolean ranged() { return far( Dungeon.hero ); }

	// ───── 무엇을 할 줄 아는지: 영웅에게서 그대로 옮겨 옴 ─────

	//{ 가까이, 멀리 } 쓰기 좋은 거리
	public enum Trick {
		//고유 기술
		SEAL( 0, 2 ), KNIGHT_GUARD( 0, 3 ), DRILL( 0, 3 ), STAFF( 0, 99 ), MAGIC_SLASH( 0, 4 ), BLINK( 0, 2 ), CLOAK( 0, 99 ), BOW( 0, 99 ), WEAPON( 0, 6 ),
		GUIDING_LIGHT( 0, 99 ), RELIC( 0, 99 ), GRAIL( 0, 99 ), FOREST_WAND( 0, 99 ), CLAY( 0, 4 ), CAPSULE( 0, 99 ), TOME( 0, 99 ), TRUMP( 0, 99 ), DECK( 0, 99 ),
		//전직
		BERSERK( 0, 3 ), GLADIATE( 0, 3 ), BATTLE_STAFF( 0, 3 ), SOUL_MARK( 0, 99 ), ASSASSINATE( 0, 99 ), FREERUN( 0, 99 ), OIL( 0, 3 ), WAND_CRAFT( 0, 99 ), SNIPE( 0, 99 ), WARDEN( 0, 99 ),
		THROW( 0, 99 ), TWO_WEAPONS( 0, 4 ), MONK( 0, 4 ), SUNRAY( 0, 99 ), SMITE( 0, 3 ), RESONANCE( 0, 99 ), CURATE( 0, 2 ), BLOOD_DIVE( 0, 99 ), BLOOD_BLADE( 0, 4 ),
		ENCHANT( 0, 3 ), CONTRACT( 0, 99 ), AURORA( 0, 6 ), FORMS( 0, 3 ), FLYING( 0, 99 ), PACK( 0, 99 ), ORDER( 0, 99 ), TOOLS( 0, 99 ), ARMY( 0, 99 ), PULL( 0, 99 ),
		SLOTS( 0, 99 ), CHIPS( 0, 99 ), ALL_IN( 0, 99 ),
		SOUTH( 0, 4 ), EAST( 0, 99 ), ROYAL( 0, 3 ), TWIN( 0, 4 ), HEAVY( 0, 5 ),
		METEOR( 0, 99 ), FROST_NOVA( 0, 4 ), JUDGMENT( 0, 99 ), EARTHQUAKE( 0, 3 ), GREATSWORD( 0, 99 ), GUST( 0, 5 ), PENTAGRAM( 0, 99 ), SHADE_HAND( 0, 99 ), SURGE( 0, 99 ),
		MOON_BLADE( 0, 99 ), PROMINENCE( 0, 99 ), RISING_BLOW( 0, 5 ),
		//특수 전직 (12-29)
		MYRIAD( 0, 99 ), COLLAPSE( 0, 99 ),
		//갑옷 능력
		HEROIC_LEAP( 0, 99 ), SHOCKWAVE( 0, 5 ), ENDURE( 0, 4 ), ELEMENTAL_BLAST( 0, 4 ), WILD_MAGIC( 0, 99 ), WARP_BEACON( 0, 99 ), MANA_RELEASE( 0, 99 ),
		SMOKE_BOMB( 0, 3 ), DEATH_MARK( 0, 99 ), SHADOW_CLONE( 0, 99 ), SPECTRAL_BLADES( 0, 99 ), NATURES_POWER( 0, 99 ), SPIRIT_HAWK( 0, 99 ),
		CHALLENGE( 0, 99 ), ELEMENTAL_STRIKE( 0, 4 ), FEINT( 0, 2 ), ASCENDED( 0, 99 ), TRINITY( 0, 4 ), POWER_OF_MANY( 0, 99 ),
		HEART_PIERCE( 0, 99 ), CRIMSON_CROWN( 0, 99 ), LIFELINE( 0, 4 ), SPIRIT_VOLLEY( 0, 99 ), SPIRIT_SURGE( 0, 99 ), SPIRIT_KING( 0, 99 ),
		ETHER_ARMOR( 0, 2 ), ETHER_DEEPEN( 0, 3 ), BEAST_RIDE( 0, 99 ), STAMPEDE( 0, 99 ), HUNT_CALL( 0, 99 ), DIMENSION_GATE( 0, 99 ), FORCED_PACT( 0, 99 ), LEGEND_CALL( 0, 99 ),
		STANCE_UNITY( 0, 4 ), SECRET_ART( 0, 6 ), AURA_BLADE( 0, 99 ),
		FATE_COIN( 0, 99 ), SHOWDOWN( 0, 99 ), SHELL_GAME( 0, 4 ), RATS( 0, 99 ), RELIC_UNLEASH( 0, 5 ), RELIC_OVERLOAD( 0, 99 ),
		//아직 전직·갑옷 능력이 없을 때
		DARK_CUT( 0, 4 ),
		//그림자 스스로의 기술: 서서 버티는 영웅을 움직이게 함
		UNDERFOOT( 3, 99 ), SPLIT( 3, 99 );

		final int near, far;
		Trick( int near, int far ){ this.near = near; this.far = far; }
	}

	//직업의 고유 기술
	private static void ofClass( Hero h, ArrayList<Trick> out ){
		switch (h.heroClass){
			case WARRIOR:
				if (h.another){ out.add( Trick.KNIGHT_GUARD ); out.add( Trick.DRILL ); }
				else out.add( Trick.SEAL );
				break;
			case MAGE:
				if (h.another){ out.add( Trick.MAGIC_SLASH ); out.add( Trick.BLINK ); }
				else out.add( Trick.STAFF );
				break;
			case ROGUE:        out.add( Trick.CLOAK ); break;
			case HUNTRESS:     out.add( Trick.BOW ); break;
			case DUELIST:      out.add( Trick.WEAPON ); break;
			case CLERIC:       out.add( Trick.GUIDING_LIGHT ); break;
			case COLLECTOR:    out.add( Trick.RELIC ); break;
			case VAMPIRE:      out.add( Trick.GRAIL ); break;
			case ELEMENTALIST: out.add( Trick.FOREST_WAND ); break;
			case MAGIC_KNIGHT: out.add( Trick.CLAY ); break;
			case TAMER:        out.add( h.another ? Trick.TOME : Trick.CAPSULE ); break;
			case GAMBLER:      out.add( Trick.TRUMP ); out.add( Trick.DECK ); break;
		}
	}

	private static Trick ofSub( Hero h ){
		switch (h.subClass){
			case BERSERKER:         return Trick.BERSERK;
			case GLADIATOR:         return Trick.GLADIATE;
			case BATTLEMAGE:        return Trick.BATTLE_STAFF;
			case WARLOCK:           return Trick.SOUL_MARK;
			case ASSASSIN:          return Trick.ASSASSINATE;
			case FREERUNNER:        return Trick.FREERUN;
			case CUTTHROAT:         return Trick.OIL;
			case WANDWRIGHT:        return Trick.WAND_CRAFT;
			case SNIPER:            return Trick.SNIPE;
			case WARDEN:            return Trick.WARDEN;
			case THROWER:           return Trick.THROW;
			case CHAMPION:          return Trick.TWO_WEAPONS;
			case MONK:              return Trick.MONK;
			case PRIEST:            return Trick.SUNRAY;
			case PALADIN:           return Trick.SMITE;
			case CHANNELER:         return Trick.RESONANCE;
			case CURATOR:           return Trick.CURATE;
			case TRUE_ANCESTOR:     return Trick.BLOOD_DIVE;
			case BLOOD_LORD:        return Trick.BLOOD_BLADE;
			case SPIRIT_ENCHANTER:  return Trick.ENCHANT;
			case SPIRIT_CONTRACTOR: return Trick.CONTRACT;
			case STARLIGHT_KNIGHT:  return Trick.AURORA;
			case FORM_KNIGHT:       return Trick.FORMS;
			case FLYING_BLADE:      return Trick.FLYING;
			case PACKMASTER:        return h.another ? Trick.ARMY : Trick.PACK;
			case COMMANDER:         return Trick.ORDER;
			case EXPLORER:          return Trick.TOOLS;
			case FATE_DEALER:       return Trick.PULL;
			case HIGH_ROLLER:       return Trick.SLOTS;
			case CHIP_SHOOTER:      return Trick.CHIPS;
			case EDGE_GAMBLER:      return Trick.ALL_IN;
			case SOUTH_SWIFT:       return Trick.SOUTH;
			case EAST_IAI:          return Trick.EAST;
			case ROYAL_GUARD:       return Trick.ROYAL;
			case TWIN_BLADES:       return Trick.TWIN;
			case HEAVY_BLADE:       return Trick.HEAVY;
			case FIRE_SCHOOL:       return Trick.METEOR;
			case ICE_SCHOOL:        return Trick.FROST_NOVA;
			case STORM_SCHOOL:      return Trick.JUDGMENT;
			case EARTH_SCHOOL:      return Trick.EARTHQUAKE;
			case STEEL_SCHOOL:      return Trick.GREATSWORD;
			case WIND_SCHOOL:       return Trick.GUST;
			case STAR_SCHOOL:       return Trick.PENTAGRAM;
			case ECLIPSE_SCHOOL:    return Trick.SHADE_HAND;
			case WATER_SCHOOL:      return Trick.SURGE;
			case MOON_SCHOOL:       return Trick.MOON_BLADE;
			case SUN_SCHOOL:        return Trick.PROMINENCE;
			case BATTLE_MAGE:       return Trick.RISING_BLOW;
			case SWORD_SAINT:       return Trick.MYRIAD;
			case GRAND_MAGE:        return Trick.COLLAPSE;
			default:                return null;
		}
	}

	private static Trick ofArmor( ArmorAbility a ){
		if (a instanceof HeroicLeap)      return Trick.HEROIC_LEAP;
		if (a instanceof Shockwave)       return Trick.SHOCKWAVE;
		if (a instanceof Endure)          return Trick.ENDURE;
		if (a instanceof ElementalBlast)  return Trick.ELEMENTAL_BLAST;
		if (a instanceof WildMagic)       return Trick.WILD_MAGIC;
		if (a instanceof WarpBeacon)      return Trick.WARP_BEACON;
		if (a instanceof ManaRelease)     return Trick.MANA_RELEASE;
		if (a instanceof SmokeBomb)       return Trick.SMOKE_BOMB;
		if (a instanceof DeathMark)       return Trick.DEATH_MARK;
		if (a instanceof ShadowClone)     return Trick.SHADOW_CLONE;
		if (a instanceof SpectralBlades)  return Trick.SPECTRAL_BLADES;
		if (a instanceof NaturesPower)    return Trick.NATURES_POWER;
		if (a instanceof SpiritHawk)      return Trick.SPIRIT_HAWK;
		if (a instanceof Challenge)       return Trick.CHALLENGE;
		if (a instanceof ElementalStrike) return Trick.ELEMENTAL_STRIKE;
		if (a instanceof Feint)           return Trick.FEINT;
		if (a instanceof AscendedForm)    return Trick.ASCENDED;
		if (a instanceof Trinity)         return Trick.TRINITY;
		if (a instanceof PowerOfMany)     return Trick.POWER_OF_MANY;
		if (a instanceof HeartPierce)     return Trick.HEART_PIERCE;
		if (a instanceof CrimsonCrown)    return Trick.CRIMSON_CROWN;
		if (a instanceof Lifeline)        return Trick.LIFELINE;
		if (a instanceof SpiritVolley)    return Trick.SPIRIT_VOLLEY;
		if (a instanceof SpiritSurge)     return Trick.SPIRIT_SURGE;
		if (a instanceof SpiritKingCall)  return Trick.SPIRIT_KING;
		if (a instanceof EtherArmor)      return Trick.ETHER_ARMOR;
		if (a instanceof EtherDeepen)     return Trick.ETHER_DEEPEN;
		if (a instanceof BeastRide)       return Trick.BEAST_RIDE;
		if (a instanceof Stampede)        return Trick.STAMPEDE;
		if (a instanceof HuntCall)        return Trick.HUNT_CALL;
		if (a instanceof DimensionGate)   return Trick.DIMENSION_GATE;
		if (a instanceof ForcedPact)      return Trick.FORCED_PACT;
		if (a instanceof LegendCall)      return Trick.LEGEND_CALL;
		if (a instanceof FateCoin)        return Trick.FATE_COIN;
		if (a instanceof com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.Showdown)  return Trick.SHOWDOWN;
		if (a instanceof com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.ShellGame) return Trick.SHELL_GAME;
		if (a instanceof com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.knight.StanceUnity) return Trick.STANCE_UNITY;
		if (a instanceof com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.knight.SecretArt)   return Trick.SECRET_ART;
		if (a instanceof com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.knight.AuraBlade)   return Trick.AURA_BLADE;
		if (a instanceof com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.collector.RelicUnleash)  return Trick.RELIC_UNLEASH;
		if (a instanceof com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.collector.RelicOverload) return Trick.RELIC_OVERLOAD;
		if (a instanceof Ratmogrify)      return Trick.RATS;
		return null;
	}

	private ArrayList<Trick> known = null;

	public ArrayList<Trick> known(){
		if (known == null){
			known = new ArrayList<>();
			Hero h = Dungeon.hero;
			if (h == null) return known;   //게임 밖의 도감
			ofClass( h, known );
			Trick sub = ofSub( h ), armor = ofArmor( h.armorAbility );
			if (sub != null) known.add( sub );
			if (armor != null) known.add( armor );
			if (sub == null || armor == null) known.add( Trick.DARK_CUT );
		}
		return known;
	}

	//영웅에게서 그 기술이 불리는 이름
	public String title( Trick t ){
		Hero h = Dungeon.hero;
		if (h.armorAbility != null && t == ofArmor( h.armorAbility )) return h.armorAbility.name();
		switch (t){
			case SEAL:          return Messages.get( BrokenSeal.class, "name" );
			case DRILL:         return SwordArt.DRILL_COMBO.title();
			case STAFF:         return staff() != null ? staff().name() : Messages.get( MagesStaff.class, "name" );
			case MAGIC_SLASH:   return MageSpell.SLASH.title();
			case BLINK:         return MageSpell.BLINK.title();
			case CLOAK:         return Messages.get( CloakOfShadows.class, "name" );
			case BOW:           return Messages.get( SpiritBow.class, "name" );
			case WEAPON:
				if (h.belongings.weapon instanceof MeleeWeapon){
					String s = Messages.get( h.belongings.weapon, "ability_name" );
					if (!s.contains( Messages.NO_TEXT_FOUND )) return Messages.titleCase( s );
				}
				break;
			case GUIDING_LIGHT: return Messages.get( GuidingLight.class, "name" );
			case RELIC:         return relic != null ? Messages.get( relic, "name" ) : Messages.get( MasterThievesArmband.class, "name" );
			case GRAIL:         return Messages.get( CrimsonGrail.class, "skill_lance" );
			case FOREST_WAND:   return Messages.get( ForestWand.class, "name" );
			case CLAY:          return Messages.get( EtherClay.class, "name" );
			case CAPSULE:       return Messages.get( TamingCapsule.class, "name" );
			case TOME:          return Messages.get( SummonTome.class, "name" );
			case TRUMP:         return Messages.get( TrumpDeck.class, "name" );
			case DECK:          return Messages.get( h.another ? BrokenDeck.class : GamblerDeck.class, "name" );
			case BERSERK:       return Messages.titleCase( Messages.get( Berserk.class, "action_name" ) );
			case GLADIATE:      return Messages.get( Combo.class, "name" );
			case MONK:          return Messages.get( MonkEnergy.MonkAbility.Flurry.class, "name" );
			case SUNRAY:        return Messages.get( Sunray.class, "name" );
			case SMITE:         return Messages.get( Smite.class, "name" );
			case BLOOD_DIVE:    return Messages.get( CrimsonGrail.class, "skill_dive" );
			case BLOOD_BLADE:   return Messages.get( CrimsonGrail.class, "skill_blade" );
			case AURORA:        return Messages.get( StarEther.class, "aurora_name" );
			case SOUTH:         return SwordArt.WILD_DANCE.title();
			case EAST:          return SwordArt.FLASH_CUT.title();
			case ROYAL:         return SwordArt.RETRIBUTION.title();
			case TWIN:          return SwordArt.SCISSOR_CUT.title();
			case HEAVY:         return SwordArt.WALL_BREAKER.title();
			case MYRIAD:        return SwordArt.MYRIAD_BLADES.title();
			case COLLAPSE:      return MageSpell.COLLAPSE.title();
			case METEOR:        return MageSpell.METEOR.title();
			case FROST_NOVA:    return MageSpell.FROST_NOVA.title();
			case JUDGMENT:      return MageSpell.JUDGMENT.title();
			case EARTHQUAKE:    return MageSpell.EARTHQUAKE.title();
			case GREATSWORD:    return MageSpell.GREATSWORD.title();
			case GUST:          return MageSpell.GUST.title();
			case PENTAGRAM:     return MageSpell.PENTAGRAM.title();
			case SHADE_HAND:    return MageSpell.SHADE_HAND.title();
			case SURGE:         return MageSpell.SURGE.title();
			case MOON_BLADE:    return MageSpell.MOON_BLADE.title();
			case PROMINENCE:    return MageSpell.PROMINENCE.title();
			case RISING_BLOW:   return MageSpell.RISING_BLOW.title();
			default: break;
		}
		return Messages.get( DarkShadow.class, t.name().toLowerCase( java.util.Locale.ENGLISH ) );
	}

	@Override
	public String description() {
		String list = "";
		for (Trick t : known()) list += (list.isEmpty() ? "" : ", ") + "_" + title( t ) + "_";
		return list.isEmpty() ? super.description() : super.description() + "\n\n" + Messages.get( this, "knows", list ) + "\n\n" + Messages.get( this, ranged() ? "habit_far" : "habit" );
	}

	// ───── 기술을 쓰는 차례 ─────

	private int total = 1;                              //이번 기술의 박자 수
	private int stance = 0, soaked = 0;                 //버티는 남은 턴, 그동안 맞은 피해
	private Class<? extends Artifact> relic = null;     //이번에 흉내 내는 유물

	@Override
	protected float[] weights() {
		ArrayList<Trick> k = known();
		float[] w = new float[k.size() + 2];
		int d = Dungeon.level.distance( pos, enemy.pos );
		if (d >= 3 && !rooted){
			boolean hurt = pelted >= HT / 6;
			if (enemy == Dungeon.hero && still >= LINGER || hurt && !ranged()) w[k.size()] = 60;
			if (hurt && ranged()) w[k.size() + 1] = 60;
		}
		for (int i = 0; i < k.size(); i++){
			Trick t = k.get( i );
			if (d < t.near || d > t.far) continue;
			w[i] = 3;
			if (slips( t ) && slip > 0) w[i] = 0;
			if (t == Trick.BLINK || t == Trick.FEINT) w[i] *= 1.4f;
		}
		return w;
	}

	//영웅에게서 멀어지는 기술: 붙은 영웅이 때릴 틈이 있어야 하므로 잇달아 쓰지 않음
	private static boolean slips( Trick t ){
		return t == Trick.BLINK || t == Trick.SMOKE_BOMB || t == Trick.SHELL_GAME || t == Trick.WARP_BEACON || t == Trick.FEINT || t == Trick.ASSASSINATE
				|| t == Trick.FREERUN || t == Trick.BEAST_RIDE;
	}

	private int beats( Trick t ){
		int more = second ? 1 : 0;
		switch (t){
			case GLADIATE: case WILD_MAGIC: case CONTRACT:                                       return 4 + (t == Trick.CONTRACT ? 0 : more);
			case SOUTH: case NATURES_POWER: case SPIRIT_SURGE:                                   return 4 + more;
			case BERSERK: case FREERUN: case FROST_NOVA: case BLOOD_BLADE: case TWIN: case AURA_BLADE:
			case BEAST_RIDE: case DIMENSION_GATE: case DEATH_MARK: case MANA_RELEASE: case RELIC_UNLEASH: return 3 + more;
			case DRILL: case MONK: case TRINITY: case LIFELINE: case FORMS:                      return 3;
			case STAFF: case BOW: case MAGIC_SLASH: case BATTLE_STAFF: case OIL: case WAND_CRAFT: case SMITE: case CLAY: case ENCHANT:
			case FOREST_WAND: case GUIDING_LIGHT: case METEOR: case JUDGMENT: case DARK_CUT: case CHIPS: case SPIRIT_HAWK: case SHOWDOWN: return 2 + more;
			case WEAPON: case EAST: case SNIPE: case WARDEN: case WARP_BEACON: case GUST: case PENTAGRAM: case SHADE_HAND: case SOUL_MARK:
			case TWO_WEAPONS: case CHALLENGE: case ASCENDED: case RESONANCE: case SPIRIT_VOLLEY: case FLYING: case GRAIL: return 2 + (t == Trick.TWO_WEAPONS || t == Trick.ASCENDED ? more : 0);
			case MOON_BLADE: case PROMINENCE: case RISING_BLOW: case RELIC_OVERLOAD:             return 2 + more;
			case MYRIAD: case COLLAPSE:                                                          return 3 + more;
			case UNDERFOOT: case HEAVY: case STANCE_UNITY:                                       return 2 + more;
			case SECRET_ART:                                                                     return style() == SwordStyle.SOUTH ? 4 + more : 1 + more;
			case SEAL: case CLOAK: case HEROIC_LEAP: case BLOOD_DIVE: case CAPSULE: case RELIC: case SURGE: case THROW: return 1 + more;
			default: return 1;
		}
	}

	@Override
	protected boolean use( int m ) {
		Trick t = at( m );
		total = beats( t );
		combo = total - 1;
		relic = t == Trick.RELIC ? pickRelic() : null;
		if (!play( t, 0 )) return false;
		shout( title( t ) );
		if (slips( t )) slip = second ? 7 : 9;
		return true;
	}

	@Override
	protected boolean beat( int m, int left ) {
		Trick t = at( m );
		if (t == null) return false;
		int i = total - 1 - left;
		//멀리서 쏘는 기술은 박자마다 다른 자리에서
		if (ranged() && i > 0 && t.far >= 99 && t != Trick.UNDERFOOT && !slips( t )) shift();
		return play( t, i );
	}

	//배운 기술 뒤에 그림자 스스로의 기술 둘
	private Trick at( int m ){
		int n = known().size();
		return m < 0 || m > n + 1 ? null : m < n ? known().get( m ) : m == n ? Trick.UNDERFOOT : Trick.SPLIT;
	}

	private Trick doing(){ return at( move ) != null ? at( move ) : Trick.DARK_CUT; }

	private void shout( String s ){
		if (sprite != null && (sprite.visible || Dungeon.level.heroFOV[pos])) sprite.showStatus( CharSprite.WARNING, s + "!" );
	}

	// ───── 가만히 서서 주고받지 않게 (12-27, 사용자 요청) ─────

	private static final int LINGER = 4;      //한자리에서 이만큼 버티면 등 뒤로 스며 나옴
	private int spot = -1;                    //영웅이 머무는 칸
	private float still = 0, seenAt = -1;     //그 칸에 머문 턴
	private int pelted = 0;                   //떨어져서 맞은 피해 (갈라지면 0부터)
	private int side = 1;                     //맴도는 쪽

	private void watch(){
		float now = Actor.now(), gap = now - seenAt;
		seenAt = now;
		if (Dungeon.hero.pos != spot){
			spot = Dungeon.hero.pos;
			still = 0;
		} else if (gap > 0 && gap < 10) still += gap;
	}

	//적을 곧게 겨눌 수 있는 자리인지
	private static boolean clear( int from, int to ){
		ArrayList<Integer> path = between( from, to, 0 );
		return !path.isEmpty() && end( path ) == to;
	}

	//적의 둘레를 도는 한 걸음 (없으면 -1)
	private int flank(){
		int w = Dungeon.level.width(), e = enemy.pos, best = -1, way = 0;
		float ax = pos % w - e % w, ay = pos / w - e / w, score = 0;
		if (Random.Int( 6 ) == 0) side = -side;
		for (int n : PathFinder.NEIGHBOURS8){
			int c = pos + n;
			if (!free( c ) || Dungeon.level.avoid[c]) continue;
			int d = Dungeon.level.distance( c, e );
			if (d < 3 || d > 7 || !clear( c, e )) continue;
			float bx = c % w - e % w, by = c / w - e / w;
			float turn = (float) ((ax * by - ay * bx) / Math.sqrt( (ax * ax + ay * ay) * (bx * bx + by * by) ));
			float s = turn * side * 10 - Math.abs( d - 4.5f ) * 0.5f + Random.Float( 0.8f );
			if (best == -1 || s > score){
				best = c;
				score = s;
				way = turn * side < 0 ? -1 : 1;
			}
		}
		if (way < 0) side = -side;   //벽에 막히면 되돌아 돎
		return best;
	}

	//쏘기 직전에 한 걸음 비켜 다른 각도에서 겨눔 (시간은 쓰지 않음)
	private void shift(){
		if (rooted || Dungeon.level.distance( pos, enemy.pos ) < 3) return;
		int to = flank(), old = pos;
		if (to == -1) return;
		move( to );
		moveSprite( old, pos );
	}

	@Override
	protected boolean roam() {
		if (rooted || Dungeon.level.distance( pos, enemy.pos ) < 3) return false;   //다가온 영웅에게서 끝없이 달아나지는 않음
		int to = flank(), old = pos;
		if (to == -1) return false;
		move( to );
		spend( 1 / speed() );
		return moveSprite( old, pos );
	}

	//바닥으로 스며들었다가 다른 자리에서 일어남
	private void sink( int to ){
		int old = pos;
		if (Dungeon.level.heroFOV[old]) CellEmitter.get( old ).burst( ShadowParticle.UP, 6 );
		pos = to;
		sprite.place( to );
		sprite.alpha( 0 );
		if (sprite.parent != null) sprite.parent.add( new AlphaTweener( sprite, 1, 0.35f ) );
		else sprite.alpha( 1 );
		if (Dungeon.level.heroFOV[to]) CellEmitter.get( to ).burst( ShadowParticle.UP, 8 );
		if (Dungeon.level.heroFOV[old] || Dungeon.level.heroFOV[to]) Sample.INSTANCE.play( Assets.Sounds.CURSED, 0.7f, 1.3f );
		Dungeon.level.occupyCell( this );
	}

	//적 둘레에서 서로 다른 각도로 겨눌 자리들 (세로 휴대폰에서도 보이는 거리). 첫 자리는 지금 있는 쪽과 멀리
	private ArrayList<Integer> posts( int n ){
		int e = enemy.pos;
		ArrayList<Integer> all = new ArrayList<>(), out = new ArrayList<>();
		for (int c : ring( e, 3, 5 )) if (free( c ) && !Dungeon.level.avoid[c] && clear( c, e )) all.add( c );
		Random.shuffle( all );
		for (int i = 0; i < n; i++){
			int best = -1;
			double far = i == 0 ? -1 : 0.45;
			for (int c : all){
				double d = i == 0 ? Math.min( 1.2, turned( c, pos ) ) : 9;
				//맞은편에 서면 같은 줄이 되므로 줄끼리의 각도로 봄
				for (int o : out){ double t = turned( c, o ); d = Math.min( d, Math.min( t, Math.PI - t ) ); }
				if (d > far){ far = d; best = c; }
			}
			if (best == -1) break;
			out.add( best );
		}
		return out;
	}

	//적에게서 본 두 자리 사이의 각도 (0~π)
	private double turned( int a, int b ){
		int w = Dungeon.level.width(), e = enemy.pos;
		double t = Math.abs( Math.atan2( a / w - e / w, a % w - e % w ) - Math.atan2( b / w - e / w, b % w - e % w ) );
		return t > Math.PI ? 2 * Math.PI - t : t;
	}

	//갈라진 그림자들이 쏘는 것
	private static Style bolt(){
		Hero h = Dungeon.hero;
		switch (h.heroClass){
			case HUNTRESS:     return Style.ARROW;
			case MAGE:         return h.another ? Style.ARCANE : staffStyle();
			case ELEMENTALIST: return Random.element( SPIRITS );
			case GAMBLER:      return Style.GOLD;
			default:           return h.another ? Style.VIOLET : Style.SHADOW;
		}
	}

	@Override
	protected boolean act() {
		watch();
		if (stance > 0 && paralysed == 0 && !ChampionStrike.pending( this )){
			if (--stance > 0){
				spend( TICK );
				return true;
			}
			if (enemy != null) answer();
			else spend( TICK );
			return true;
		}
		//살려 보낸 보스가 함께 싸우는 동안에는 셋에 한 번쯤 그쪽을 노림 (새 기술을 고를 때마다)
		if (combo == 0 && wait <= 1 && !ChampionStrike.pending( this ) && Dungeon.level instanceof CitadelSquareLevel){
			Champion f = ((CitadelSquareLevel) Dungeon.level).helper();
			if (f != null && fieldOfView != null && fieldOfView.length == Dungeon.level.length()){
				if (fieldOfView[f.pos] && still < LINGER && Random.Int( 3 ) == 0) enemy = f;
				else if (fieldOfView[Dungeon.hero.pos] && Dungeon.hero.invisible <= 0) enemy = Dungeon.hero;
			}
		}
		return super.act();
	}

	@Override
	public int defenseSkill( Char enemy ) { return SparedGrace.sure( enemy ) ? 0 : super.defenseSkill( enemy ); }

	@Override
	protected int guard( int dmg, Object src ) {
		dmg = SparedGrace.dealt( this, dmg, src );
		if (Dungeon.level.distance( pos, Dungeon.hero.pos ) >= 3) pelted += dmg;
		if (stance <= 0) return dmg;
		soaked += dmg;
		if (sprite != null && Dungeon.level.heroFOV[pos]){
			sprite.showStatus( CharSprite.NEUTRAL, Messages.get( RoyalCommander.class, "blocked" ) );
			Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY );
		}
		return Math.max( 1, dmg / 3 );
	}

	private boolean brace( int turns ){
		stance = turns + 1;
		soaked = 0;
		combo = 0;
		if (sprite != null && Dungeon.level.heroFOV[pos]) MageFX.play( FxSheet.R_OATH, sprite.center() );
		Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 1f, 0.7f );
		spend( TICK );
		return true;
	}

	//버틴 뒤의 되갚음
	private void answer(){
		Trick t = doing();
		if (t == Trick.KNIGHT_GUARD) cut( Style.STEEL, 2, 130, 28, 42, FxSheet.N_ARCB, Way.ARC );
		else if (t == Trick.ROYAL) aim( Style.ROYAL, ring( pos, 1, 2 ), 30, 44, 1 ).fx( FxSheet.R_HIT, Way.MIDDLE, pos, pos ).push( pos, 2 );
		else {
			int more = Math.min( 20, soaked / 8 );
			aim( Style.STEEL, ring( pos, 1, 2 ), 24 + more, 36 + more, 1 ).art( Art.BASH, pos, pos ).push( pos, 2 );
		}
	}

	@Override
	public void onStrike( boolean hit, int from ) {
		if (sprite == null || enemy == null) return;
		if (pos != from || Dungeon.level.distance( pos, enemy.pos ) <= 3) sprite.swing( enemy.pos );
	}

	// ───── 자주 쓰는 모양 ─────

	//앞을 베어 냄 (먼저 한 걸음 다가섬)
	private ChampionStrike cut( Style s, int range, float degrees, int min, int max, FxSheet fx, Way way ){
		step();
		return aim( s, cone( enemy.pos, range, degrees ), min, max, 0 ).fx( fx, way, pos, enemy.pos );
	}

	//피의 검: 내려베기와 올려베기를 번갈아
	private void sweep( int i, int range, float degrees ){
		step();
		aim( Style.BLOOD, cone( enemy.pos, range, degrees ), 26, 38, 0 ).art( i % 2 == 0 ? Art.BLOOD_DOWN : Art.BLOOD_UP, pos, enemy.pos ).drain( 0.3f );
	}

	//곧은 줄
	private boolean shot( Style s, int len, int min, int max, FxSheet fx ){
		ArrayList<Integer> path = line( enemy.pos, len );
		if (path.isEmpty()) return false;
		cast();
		ChampionStrike c = aim( s, path, min, max, 0 );
		if (fx != null) c.fx( fx, Way.STREAK, pos, end( path ) );
		return true;
	}

	//줄을 세 칸 너비로
	private ArrayList<Integer> wide( ArrayList<Integer> path ){
		HashSet<Integer> out = new HashSet<>( path );
		int w = Dungeon.level.width(), n = path.size() < 2 ? ChampionStrike.away( pos, path.get( 0 ) ) : ChampionStrike.away( path.get( 0 ), end( path ) );
		int dx = Math.round( ((n + w + 1) % w) - 1 ), dy = (n - dx) / w;
		for (int c : path){
			if (dx != 0 && dy != 0){
				if (floor( c + dx )) out.add( c + dx );
				if (floor( c + dy * w )) out.add( c + dy * w );
			} else {
				int side = dx == 0 ? 1 : w;
				if (floor( c + side )) out.add( c + side );
				if (floor( c - side )) out.add( c - side );
			}
		}
		out.remove( pos );
		return new ArrayList<>( out );
	}

	//달려들며 벰. halt: 맞은 이 앞에서 멈춤
	private ChampionStrike rush( Style s, int past, boolean halt, int min, int max, FxSheet fx ){
		if (rooted) return null;
		ArrayList<Integer> path = line( enemy.pos, Dungeon.level.distance( pos, enemy.pos ) + past );
		if (path.isEmpty()) return null;
		return aim( s, path, min, max, 0 ).fx( fx, Way.STREAK, pos, end( path ) ).dash( path, halt );
	}

	//뛰어내림
	private boolean leapOn( Style s, int min, int max ){
		if (rooted) return false;
		int e = enemy.pos;
		aim( s, ring( e, 0, 1 ), min, max, 0 ).art( Art.LAND, pos, e ).leap( e );
		return true;
	}

	//적 둘레 여기저기에 3x3
	private ArrayList<Integer> spots( int n, int spread, int r ){
		HashSet<Integer> cells = new HashSet<>();
		ArrayList<Integer> near = ring( enemy.pos, 1, spread );
		for (int i = 0; i < n && (i == 0 || !near.isEmpty()); i++) cells.addAll( ring( i == 0 ? enemy.pos : Random.element( near ), 0, r ) );
		return new ArrayList<>( cells );
	}

	//부채꼴로 갈라지는 줄들
	private ArrayList<Integer> fan( int n, float gap, int len ){
		HashSet<Integer> out = new HashSet<>();
		int w = Dungeon.level.width();
		double a = Math.atan2( enemy.pos / w - pos / w, enemy.pos % w - pos % w );
		for (int i = 0; i < n; i++){
			double b = a + Math.toRadians( (i - (n - 1) / 2f) * gap );
			for (int k = 1; k <= len; k++){
				int x = pos % w + (int) Math.round( Math.cos( b ) * k ), y = pos / w + (int) Math.round( Math.sin( b ) * k );
				if (x < 0 || y < 0 || x >= w || y >= Dungeon.level.height() || !floor( x + y * w )) break;
				out.add( x + y * w );
			}
		}
		out.remove( pos );
		return new ArrayList<>( out );
	}

	//적을 지나는 줄 n개를 따라 무언가가 달려듦
	private boolean charge( Style s, int n, int min, int max, float extra ){
		int w = Dungeon.level.width(), e = enemy.pos;
		int[] ways = { 1, w, w + 1, w - 1 };
		Random.shuffle( ways );
		cast();
		float k = n == 1 ? 1f : 0.65f;
		boolean first = true;
		for (int i = 0; i < Math.min( 4, n ); i++){
			int d = Random.Int( 2 ) == 0 ? ways[i] : -ways[i];
			int a = e, b = e;
			for (int j = 0; j < 4 && floor( a - d ); j++) a -= d;
			for (int j = 0; j < 4 && floor( b + d ); j++) b += d;
			ArrayList<Integer> path = new ArrayList<>();
			for (int c = a; ; c += d){
				if (c != pos) path.add( c );
				if (c == b) break;
			}
			ChampionStrike c = first ? aim( s, path, Math.round( min * k ), Math.round( max * k ), extra )
					: ChampionStrike.aim( this, s, path, Math.round( min * k ), Math.round( max * k ), extra );
			c.herd( a, b );
			first = false;
		}
		return true;
	}

	private void shield( int n ){
		Buff.affect( this, Barrier.class ).setShield( Math.round( n * 0.7f ) );   //여러 기술이 방어막을 두르므로 조금 얇게
		if (sprite != null && Dungeon.level.heroFOV[pos]) new SheetFX( FxSheet.A_ARMOR ).on( sprite, 0, 0 ).fade( 0.6f ).show();
	}

	private void mend( int n ){
		n = Math.min( n, HT / 2 - HP );
		if (n <= 0) return;
		HP += n;
		if (sprite != null) sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( n ), FloatingText.HEALING );
	}

	private void smoke( int cell ){
		if (!Dungeon.level.heroFOV[cell]) return;
		CellEmitter.get( cell ).burst( SmokeParticle.FACTORY, 8 );
		Sample.INSTANCE.play( Assets.Sounds.PUFF );
	}

	//적 곁의 빈칸 가운데 나에게서 가장 먼 칸 (등 뒤)
	private int behind(){
		int best = -1;
		for (int n : PathFinder.NEIGHBOURS8) if (free( enemy.pos + n ) && (best == -1 || Dungeon.level.trueDistance( enemy.pos + n, pos ) > Dungeon.level.trueDistance( best, pos ))) best = enemy.pos + n;
		return best;
	}

	private void toss( int cell, Item look ){
		if (sprite != null && sprite.parent != null && Dungeon.level.heroFOV[pos]) ((MissileSprite) sprite.parent.recycle( MissileSprite.class )).reset( pos, cell, look, null );
	}

	// ───── 원소 ─────

	private static final Style[] SPIRITS = { Style.WATER, Style.FIRE, Style.EARTH, Style.WIND };
	private static final Style[] WILD = { Style.FIRE, Style.ICE, Style.STORM, Style.ARCANE, Style.EARTH, Style.LIGHT };

	private static MagesStaff staff(){ return Dungeon.hero.belongings.getItem( MagesStaff.class ); }

	//지팡이에 깃든 마법 막대의 원소
	private static Style staffStyle(){
		MagesStaff st = staff();
		Class<? extends Wand> c = st == null ? null : st.wandClass();
		if (c == null) return Style.ARCANE;
		if (WandOfFireblast.class.isAssignableFrom( c ))      return Style.FIRE;
		if (WandOfFrost.class.isAssignableFrom( c ))          return Style.ICE;
		if (WandOfLightning.class.isAssignableFrom( c ))      return Style.STORM;
		if (WandOfPrismaticLight.class.isAssignableFrom( c )) return Style.LIGHT;
		if (WandOfLivingEarth.class.isAssignableFrom( c ))    return Style.EARTH;
		if (WandOfBlastWave.class.isAssignableFrom( c ))      return Style.WIND;
		if (WandOfRegrowth.class.isAssignableFrom( c ))       return Style.VINE;
		if (WandOfTransfusion.class.isAssignableFrom( c ))    return Style.BLOOD;
		if (WandOfCorruption.class.isAssignableFrom( c ) || WandOfDisintegration.class.isAssignableFrom( c ) || WandOfCorrosion.class.isAssignableFrom( c )) return Style.DEATH;
		return Style.ARCANE;
	}

	//원소에 어울리는 줄 그림 (없으면 칸마다 터지는 그림으로 충분함)
	private static FxSheet streak( Style s ){
		switch (s){
			case ARCANE: case ETHER: return FxSheet.C_BEAM;
			case WIND:  return FxSheet.W_CUT;
			case WATER: return FxSheet.Q_STREAM;
			case BLOOD: return FxSheet.S_CUT;
			case DEATH: return FxSheet.E_LINES;
			default: return null;
		}
	}

	private static FxSheet arc( Style s ){
		switch (s){
			case BLOOD: case FIRE: return FxSheet.S_ARC;
			case ROYAL: case GOLD: case LIGHT: return FxSheet.R_ARC;
			case SHADOW: case DEATH: return FxSheet.E_ARC;
			case WATER: case WIND: case VINE: return FxSheet.T_ARC;
			default: return FxSheet.N_ARC;
		}
	}

	// ───── 유물수집가: 끼고 있는 유물 가운데 하나를 흉내 냄 ─────

	private static Class<? extends Artifact> pickRelic(){
		ArrayList<Class<? extends Artifact>> worn = new ArrayList<>();
		if (Dungeon.hero.belongings.artifact != null) worn.add( Dungeon.hero.belongings.artifact.getClass() );
		if (Dungeon.hero.belongings.misc instanceof Artifact) worn.add( ((Artifact) Dungeon.hero.belongings.misc).getClass() );
		return worn.isEmpty() ? MasterThievesArmband.class : Random.element( worn );
	}

	private boolean relic( int i ){
		int e = enemy.pos;
		if (relic == EtherealChains.class){
			//붙잡아 끌어당김
			ArrayList<Integer> path = line( e, 12 );
			if (path.size() < 2) return false;
			cast();
			aim( Style.STEEL, path, 22, 34, 0 ).fx( FxSheet.T_CHAIN, Way.STREAK, pos, end( path ) ).pull( 3 );
			return true;
		}
		if (relic == CloakOfShadows.class) return ambush( 28, 42 );
		if (relic == TimekeepersHourglass.class){
			//멈춘 자리: 가장자리가 먼저, 가운데가 나중에
			if (i == 0) anchor = e;
			aim( Style.STAR, i == 0 ? ring( anchor, 1, 2 ) : ring( anchor, 0, 1 ), 26, 38, 0 );
			return true;
		}
		if (relic == DriedRose.class){ aim( Style.ETHER, rays( e, 4, i % 2 == 0, i % 2 == 1 ), 26, 38, 0 ); return true; }
		if (relic == SandalsOfNature.class){ aim( Style.VINE, spots( second ? 4 : 3, 2, 1 ), 20, 30, 0 ); return true; }
		if (relic == AlchemistsToolkit.class){ aim( Style.BOMB, spots( second ? 4 : 3, 3, 1 ), 30, 44, 1 ); return true; }
		if (relic == UnstableSpellbook.class){ aim( Random.element( WILD ), ring( e, 0, 1 ), 26, 38, 0 ); return true; }
		if (relic == GuidingLantern.class) return shot( Style.LIGHT, 12, 26, 38, null );
		if (relic == ChaliceOfBlood.class || relic == CrimsonGrail.class){ aim( Style.BLOOD, rays( e, 3, true, false ), 26, 38, 0 ).drain( 0.5f ); return true; }
		//대도의 팔찌와 그 밖의 유물: 바닥에서 솟는 그림자 손
		aim( Style.DEATH, ring( e, 0, 1 ), 26, 38, 0 );
		return true;
	}

	private boolean ambush( int min, int max ){
		int to = behind();
		if (to == -1 || rooted) return false;
		smoke( pos );
		hop( to, false );
		smoke( to );
		aim( Style.SHADOW, cone( enemy.pos, 2, 120 ), min, max, 0 ).fx( FxSheet.E_ARC, Way.ARC, pos, enemy.pos ).bleed( 8 );
		return true;
	}

	private SwordStyle style(){ return SwordStyle.of( Dungeon.hero ); }

	//영웅의 검술에 맞는 오의
	private boolean secret( int i ){
		int e = enemy.pos;
		switch (style()){
			case NORTH: default: return rush( Style.STEEL, 5, false, 36, 52, FxSheet.N_THRUST ) != null;
			case SOUTH: aim( Style.STEEL, i % 2 == 0 ? rays( e, 1, true, false ) : rays( e, 1, false, true ), 18, 28, 0 ).fx( FxSheet.S_CUT, Way.TURN, pos, e ); return true;
			case EAST:  aim( Style.STEEL, cone( e, 4, 100 ), 38, 54, 1 ).fx( FxSheet.E_ARCB, Way.ARC, pos, e ); return true;
			case ROYAL: aim( Style.LIGHT, ring( e, 0, 1 ), 36, 52, 1 ).fx( FxSheet.R_JUDGE, Way.FLOOR, e, e ); return true;
			case TWIN:  aim( Style.STEEL, ring( pos, 1, 2 ), 32, 46, 1 ).art( Art.SPIN, pos, pos ); return true;
			case HEAVY: return leapOn( Style.QUAKE, 36, 52 );
			case SAINT: {
				ArrayList<Integer> path = line( e, 7 );
				if (path.isEmpty()) return false;
				aim( Style.LIGHT, path, 38, 54, 1 ).fx( FxSheet.X_WAVE, Way.FLY, pos, end( path ) );
				return true;
			}
		}
	}

	// ───── 기술마다 i번째 박자 ─────

	private boolean play( Trick t, int i ){
		int e = enemy.pos, end = total - 1;
		switch (t){

			// ── 전사·기사단장 ──
			case SEAL:
				if (i == 0) shield( 50 );
				else step();
				aim( Style.STEEL, ring( pos, 1, second ? 2 : 1 ), 26, 38, second ? 1 : 0 ).art( Art.BASH, pos, pos ).push( pos, 2 );
				return true;
			case KNIGHT_GUARD: return brace( 2 );
			case DRILL:
				if (i < end) cut( Style.STEEL, 2, 120, 24, 36, FxSheet.N_ARC, Way.ARC );
				else {
					step();
					ArrayList<Integer> path = line( enemy.pos, 3 );
					if (path.isEmpty()) return false;
					aim( Style.STEEL, path, 32, 46, 0 ).fx( FxSheet.N_THRUST, Way.TURN, pos, end( path ) );
				}
				return true;
			case BERSERK:
				if (i == 0) shield( 40 );
				cut( Style.STEEL, 2, 150, 22 + 5 * i, 34 + 5 * i, FxSheet.S_ARC, Way.ARC );
				return true;
			case GLADIATE:
				if (i < end){
					cut( Style.STEEL, 1, 120, 18, 28, FxSheet.N_ARC, Way.ARC );
					return true;
				}
				step();
				aim( Style.STEEL, ring( enemy.pos, 0, 1 ), 34, 50, 0 ).art( Art.BASH, pos, enemy.pos ).push( pos, 2 );
				return true;
			case SOUTH:
				cut( Style.STEEL, 2, 110, 18, 28, FxSheet.S_ARC, Way.ARC );
				return true;
			case EAST:
				if (i == 0){
					ChampionStrike s = rush( Style.STEEL, 4, false, 38, 54, FxSheet.E_LINE );
					return s != null;
				}
				aim( Style.STEEL, ring( pos, 1, 2 ), 28, 42, 1 ).fx( FxSheet.E_ARCB, Way.ARC, pos, e );
				return true;
			case ROYAL: return brace( 2 );
			case TWIN:
				if (i < end){
					step();
					aim( Style.STEEL, rays( pos, 3, i % 2 == 1, i % 2 == 0 ), 24, 36, 0 ).fx( FxSheet.T_CROSS, Way.TURN, pos, enemy.pos );
				} else aim( Style.STEEL, ring( pos, 1, second ? 2 : 1 ), 28, 42, second ? 1 : 0 ).art( Art.SPIN, pos, pos );
				return true;
			case HEAVY:
				//무겁게 두 번 내려치고, 뛰어올라 내리찍음
				if (i < end) cut( Style.STEEL, 2, 130, 30, 44, FxSheet.H_ARC, Way.ARC );
				else aim( Style.QUAKE, ring( pos, 1, 2 ), 34, 50, 1 ).fx( FxSheet.H_SLAM, Way.FLOOR, pos, pos );
				return true;
			case STANCE_UNITY:
				if (i == 0) return brace( 2 );
				cut( Style.STEEL, 2, 150, 30, 44, FxSheet.R_ARC, Way.ARC );
				return true;
			case SECRET_ART: return secret( i );
			case AURA_BLADE: {
				//검기를 곧게 날림
				ArrayList<Integer> path = line( enemy.pos, 7 );
				if (path.isEmpty()) return false;
				cast();
				aim( Style.ETHER, path, 26, 38, 0 ).fx( FxSheet.E_LINE, Way.STREAK, pos, end( path ) );
				return true;
			}
			case HEROIC_LEAP: return leapOn( Style.EARTH, 32, 46 );
			case SHOCKWAVE:
				aim( Style.EARTH, cone( e, 5, 75 ), 30, 44, 1 ).fx( FxSheet.E_SLIDE, Way.TURN, pos, e );
				return true;
			case ENDURE: return brace( 2 );

			// ── 마법사·마도사 ──
			case STAFF: {
				Style s = staffStyle();
				if (s == Style.FIRE){
					cast();
					aim( s, cone( e, 4, 60 ), 24, 36, 0 ).fx( FxSheet.F_BREATH, Way.TURN, pos, e );
					return true;
				}
				if (s == Style.STORM || s == Style.VINE || s == Style.LIGHT){
					cast();
					aim( s, i % 2 == 0 ? ring( e, 0, 1 ) : rays( e, 3, true, false ), 24, 36, 0 );
					return true;
				}
				return shot( s, 16, 26, 38, streak( s ) );
			}
			case MAGIC_SLASH:
				cut( Style.ARCANE, 3, 90, 26, 38, FxSheet.A_SLASH, Way.TURN );
				return true;
			case BLINK: {
				int to = away( 4, 6 );
				if (to == -1) return false;
				int old = pos;
				hop( to, true );
				aim( Style.ARCANE, ring( old, 0, 1 ), 26, 38, 0 ).fx( FxSheet.A_WAKE, Way.FLOOR, old, old ).push( old, 1 );
				return true;
			}
			case BATTLE_STAFF: {
				Style s = staffStyle();
				cut( s, 2, 120, 28, 42, arc( s ), Way.ARC );
				return true;
			}
			case SOUL_MARK:
				cast();
				aim( Style.DEATH, i == 0 ? ring( e, 0, 1 ) : rays( e, 3, true, false ), 26, 38, 0 ).drain( 0.5f );
				return true;
			case ELEMENTAL_BLAST:
				cast();
				aim( staffStyle(), ring( pos, 1, 3 ), 32, 46, 1 );
				return true;
			case WILD_MAGIC: {
				Style s = Random.element( WILD );
				cast();
				if (Random.Int( 2 ) == 0 && shot( s, 14, 22, 32, streak( s ) )) return true;
				aim( s, ring( e, 0, 1 ), 22, 32, 0 );
				return true;
			}
			case WARP_BEACON:
				if (i == 0){
					int to = away( 3, 6 );
					if (to == -1) return false;
					anchor = pos;
					MageFX.play( FxSheet.CIRCLE_ARCANE, MageFX.floor( pos ) );
					hop( to, true );
					return shot( Style.ARCANE, 14, 24, 36, FxSheet.C_BEAM );
				}
				if (anchor >= 0 && free( anchor )) hop( anchor, true );
				aim( Style.ARCANE, ring( pos, 1, 2 ), 28, 42, 1 );
				return true;
			case MANA_RELEASE:
				cast();
				aim( Style.ARCANE, rays( pos, 24, i % 2 == 0, i % 2 == 1 ), 26, 38, 0 );
				return true;
			case METEOR:
				cast();
				aim( Style.FIRE, ring( e, 0, 1 ), 30, 42, 0 ).art( Art.METEOR, pos, e );
				if (Dungeon.level.heroFOV[e]) MageFX.fall( FxSheet.F_METEOR, MageFX.floor( e ), 0.1f, 0.6f, 90, 30, 0.1f, null );
				return true;
			case FROST_NOVA:
				if (i == 0) anchor = pos;
				aim( Style.ICE, ring( anchor, 1 + 2 * i, 2 + 2 * i ), 26, 38, 0 );
				return true;
			case JUDGMENT:
				cast();
				aim( Style.STORM, rays( e, 4, i % 2 == 0, i % 2 == 1 ), 26, 38, 0 );
				return true;
			case EARTHQUAKE:
				shield( 40 );
				aim( Style.EARTH, ring( pos, 1, 3 ), 32, 46, 1 ).fx( FxSheet.E_QUAKE, Way.LAY, pos, pos );
				return true;
			case GREATSWORD:
				cast();
				aim( Style.STEEL, ring( e, 0, second ? 2 : 1 ), 36, 52, 1 ).fx( FxSheet.T_CRATER, Way.FLOOR, e, e );
				if (Dungeon.level.heroFOV[e]) MageFX.fall( FxSheet.T_GREAT, MageFX.floor( e ), 0.3f, 0.35f, 110, 0, 0.5f, null );
				return true;
			case GUST:
				if (i > 0) return shot( Style.WIND, 12, 26, 38, FxSheet.W_CUT );
				cast();
				aim( Style.WIND, cone( e, 5, 70 ), 24, 36, 0 ).fx( FxSheet.W_GUST, Way.TURN, pos, e ).push( pos, 3 );
				return true;
			case PENTAGRAM: {
				cast();
				if (i > 0){
					aim( Style.STAR, ring( anchor, 0, 1 ), 30, 44, 0 );
					return true;
				}
				anchor = e;
				ArrayList<Integer> star = rays( e, 3, false, true );
				star.addAll( ring( e, 2, 2 ) );
				aim( Style.STAR, star, 26, 38, 0 ).art( Art.PENTA, pos, e );
				return true;
			}
			case SHADE_HAND:
				cast();
				if (i == 0) aim( Style.DEATH, ring( e, 0, 1 ), 26, 38, 0 );
				else aim( Style.DEATH, cone( e, 4, 80 ), 28, 42, 0 ).fx( FxSheet.D_REAP, Way.TURN, pos, e ).drain( 0.4f );
				return true;
			case MYRIAD: {
				//빛의 검이 거듭 내리꽂히고, 마지막에는 검기가 곧게 뻗음
				cast();
				ArrayList<Integer> path = i < end ? null : line( e, 8 );
				if (path != null && !path.isEmpty()) aim( Style.LIGHT, path, 32, 46, 0 ).fx( FxSheet.X_WAVE, Way.FLY, pos, end( path ) );
				else aim( Style.LIGHT, i % 2 == 0 ? ring( e, 0, 1 ) : rays( e, 2, true, false ), 26, 38, 0 ).fx( FxSheet.X_PILLAR, Way.FLOOR, e, e );
				return true;
			}
			case COLLAPSE:
				//원소를 바꿔 가며 몰아친 뒤, 모인 원소를 한꺼번에 터뜨림
				cast();
				if (i == end) aim( Style.LIGHT, ring( e, 0, 3 ), 36, 52, 1 ).fx( FxSheet.G_COLLAPSE, Way.FLOOR, e, e );
				else if (i == 0) aim( Style.FIRE, ring( e, 0, 1 ), 26, 38, 0 ).fx( FxSheet.F_METEOR_HIT, Way.FLOOR, e, e );
				else if (i == 1) aim( Style.STORM, rays( e, 3, true, false ), 26, 38, 0 );
				else aim( Style.WIND, cone( e, 5, 70 ), 24, 36, 0 ).fx( FxSheet.W_GUST, Way.TURN, pos, e ).push( pos, 2 );
				return true;
			case MOON_BLADE: {
				//초승달이 날아갔다 되돌아오고, 마지막에는 달무리가 번짐
				if (i > 0 && i == end){
					cast();
					aim( Style.STAR, ring( pos, 1, 2 ), 26, 38, 1 ).fx( FxSheet.M_HALO, Way.FLOOR, pos, pos );
					return true;
				}
				ArrayList<Integer> path = line( e, 9 );
				if (path.isEmpty()) return false;
				cast();
				aim( Style.STAR, path, 24, 36, 0 ).fx( FxSheet.M_BLADE, Way.FLY, pos, end( path ) );
				return true;
			}
			case PROMINENCE:
				//영웅이 선 자리의 해가 터지고, 제 둘레에서 여덟 갈래로 뻗음
				cast();
				if (i % 2 == 0) aim( Style.LIGHT, ring( e, 0, 1 ), 26, 38, 0 ).fx( FxSheet.O_FLARE, Way.FLOOR, e, e );
				else {
					ArrayList<Integer> sun = rays( pos, 4, true, true );
					sun.remove( (Integer) pos );
					aim( Style.LIGHT, sun, 30, 44, 0 ).fx( FxSheet.O_PROM, Way.FLOOR, pos, pos );
				}
				return true;
			case RISING_BLOW:
				//달려들어 베고, 몸을 돌려 둘레를 휩쓺
				if (i < end) return rush( Style.VIOLET, 4, false, 24, 36, FxSheet.B_TRAIL ) != null;
				aim( Style.VIOLET, ring( pos, 1, 2 ), 32, 46, 1 ).fx( FxSheet.B_WHIRL, Way.FLOOR, pos, pos );
				return true;
			case SURGE: {
				ArrayList<Integer> path = line( e, 10 );
				if (path.isEmpty()) return false;
				cast();
				aim( Style.WATER, wide( path ), 28, 42, 1 ).fx( FxSheet.Q_TIDAL, Way.TURN, pos, e ).push( pos, 3 );
				return true;
			}

			// ── 도적 ──
			case CLOAK: return ambush( 28, 42 );
			case ASSASSINATE: {
				int to = away( 2, 5 );
				if (to == -1 || rooted) return false;
				smoke( pos );
				hop( to, false );
				ArrayList<Integer> path = line( enemy.pos, Dungeon.level.distance( pos, enemy.pos ) + 3 );
				if (path.isEmpty()) return false;
				aim( Style.SHADOW, path, 42, 60, 1 ).fx( FxSheet.E_LINE, Way.STREAK, pos, end( path ) ).dash( path, false ).bleed( 10 );
				return true;
			}
			case FREERUN: return rush( Style.SHADOW, 3, false, 22, 34, FxSheet.E_LINES ) != null;
			case OIL: {
				Style s = Random.element( new Style[]{ Style.FIRE, Style.ICE, Style.STORM, Style.DEATH } );
				cut( s, 2, 120, 26, 38, arc( s ), Way.ARC ).bleed( 6 );
				return true;
			}
			//막대 장인: 쏠 때마다 다른 마법이 다른 모양(부채꼴·폭발·광선)으로 나감
			case WAND_CRAFT: {
				Style s = Random.element( new Style[]{ Style.FIRE, Style.ICE, Style.STORM, Style.EARTH, Style.LIGHT, Style.DEATH, Style.VINE } );
				cast();
				switch (i % 3){
					case 0:  aim( s, cone( e, 4, 60 ), 24, 36, 0 ); break;
					case 1:  aim( s, ring( e, 0, 1 ), 26, 38, 0 ); break;
					default: return shot( s, 16, 26, 38, streak( s ) );
				}
				return true;
			}
			case SMOKE_BOMB: {
				int to = away( 4, 6 );
				if (to == -1 || rooted) return false;
				int old = pos;
				hop( to, false );
				smoke( old );
				aim( Style.SHADOW, ring( old, 0, 2 ), 24, 36, 1 ).hex( Blindness.class, 4 );
				return true;
			}
			case DEATH_MARK:
				cast();
				if (i < end) aim( Style.DEATH, rays( e, 3, i % 2 == 0, i % 2 == 1 ), 22, 32, 0 );
				else aim( Style.DEATH, ring( e, 0, 1 ), 34, 50, 0 ).fx( FxSheet.D_HIT, Way.MIDDLE, e, e );
				return true;
			case SHADOW_CLONE: return charge( Style.SHADOW, second ? 4 : 3, 34, 50, 0 );

			// ── 사냥꾼 ──
			case BOW: case NATURES_POWER: {
				boolean quick = t == Trick.NATURES_POWER;
				//곧은 화살 → 부채꼴 → 화살비 (자연의 힘은 곧은 화살 사이에 부채꼴)
				if (i % 3 == (quick ? 2 : 1)){
					cast();
					aim( Style.ARROW, fan( second ? 5 : 3, 20, 14 ), quick ? 18 : 24, quick ? 28 : 36, 0 ).art( Art.ARROWS, pos, e );
					return true;
				}
				if (!quick && i % 3 == 2){
					ArrayList<Integer> near = ring( e, 1, 2 ), cells = new ArrayList<>();
					cells.add( e );
					for (int n = Math.round( near.size() * 0.45f ); n > 0 && !near.isEmpty(); n--) cells.add( near.remove( Random.Int( near.size() ) ) );
					cast();
					aim( Style.ARROW, cells, 24, 36, 0 );
					return true;
				}
				ArrayList<Integer> path = line( e, 24 );
				if (path.isEmpty()) return false;
				cast();
				aim( Style.ARROW, path, quick ? 18 : 26, quick ? 28 : 38, 0 ).art( Art.ARROW, pos, end( path ) );
				return true;
			}
			case SNIPE:
				cast();
				if (i == 0){
					ArrayList<Integer> path = line( e, 24 );
					if (path.isEmpty()) return false;
					aim( Style.ARROW, path, 32, 46, 0 ).art( Art.ARROW, pos, end( path ) );
				} else aim( Style.ARROW, fan( second ? 5 : 3, 24, 12 ), 26, 38, 0 ).art( Art.ARROWS, pos, e );
				return true;
			case WARDEN:
				cast();
				if (i == 0) aim( Style.VINE, spots( second ? 4 : 3, 2, 1 ), 20, 30, 0 );
				else aim( Style.ARROW, rays( e, 3, true, false ), 26, 38, 0 );
				return true;
			case THROW: case TOOLS: {
				ArrayList<Integer> near = ring( e, 1, 3 );
				HashSet<Integer> cells = new HashSet<>();
				for (int k = 0; k < 3; k++){
					int at = k == 0 || near.isEmpty() ? e : Random.element( near );
					cells.addAll( ring( at, 0, 1 ) );
					Item look = Dungeon.hero.belongings.weapon instanceof Item && k == 0 ? Dungeon.hero.belongings.weapon : new ThrowingKnife();
					toss( at, look );
				}
				aim( t == Trick.THROW ? Style.STEEL : Style.BOMB, cells, 30, 44, 1 );
				return true;
			}
			case SPECTRAL_BLADES:
				cast();
				aim( Style.ETHER, fan( second ? 5 : 3, 20, 12 ), 30, 44, 0 ).art( Art.KNIVES, pos, e );
				return true;
			case SPIRIT_HAWK: {
				ArrayList<Integer> path = rays( e, 6, i % 2 == 0, i % 2 == 1 );
				aim( Style.WIND, path, 24, 36, 0 ).fx( FxSheet.W_LIFT, Way.FLOOR, e, e ).bleed( 8 );
				return true;
			}

			// ── 결투자 ──
			case WEAPON:
				if (i == 0 && Dungeon.level.distance( pos, e ) >= 2) return rush( Style.STEEL, 1, true, 32, 46, FxSheet.N_CUT ) != null;
				cut( Style.STEEL, 2, 130, 28, 42, FxSheet.N_ARCB, Way.ARC );
				return true;
			case TWO_WEAPONS:
				step();
				aim( i % 2 == 0 ? Style.STEEL : Style.ROYAL, rays( pos, 4, i % 2 == 0, i % 2 == 1 ), 28, 42, 0 ).art( Art.CROSS, pos, pos );
				return true;
			case MONK:
				if (i < end){
					cut( Style.STEEL, 1, 120, 18, 28, FxSheet.N_BASH, Way.TURN );
					return true;
				} else {
					ArrayList<Integer> path = line( e, 5 );
					if (path.isEmpty()) return false;
					aim( Style.STEEL, path, 32, 46, 0 ).art( Art.BASH, pos, end( path ) ).push( pos, 4 ).dash( path, true );
					return true;
				}
			case CHALLENGE:
				//결투: 멀리 있는 자리부터 막아 곁으로 불러들임
				if (i == 0) aim( Style.ROYAL, ring( pos, 3, 7 ), 28, 42, 1 );
				else aim( Style.ROYAL, ring( pos, 1, 1 ), 32, 46, 0 ).fx( FxSheet.R_HIT, Way.MIDDLE, pos, pos );
				return true;
			case ELEMENTAL_STRIKE:
				aim( Random.element( new Style[]{ Style.FIRE, Style.ICE, Style.STORM } ), cone( e, 4, 90 ), 32, 46, 1 ).fx( FxSheet.N_ARCB, Way.ARC, pos, e );
				return true;
			case FEINT: {
				int side = -1;
				for (int n : PathFinder.NEIGHBOURS8) if (free( pos + n ) && (side == -1 || Random.Int( 2 ) == 0)) side = pos + n;
				if (side == -1 || rooted) return false;
				int old = pos;
				hop( side, false );
				smoke( old );
				aim( Style.STEEL, ring( old, 0, 1 ), 30, 44, 0 ).art( Art.CROSS, old, old );
				return true;
			}

			// ── 성직자 ──
			case GUIDING_LIGHT: return shot( Style.LIGHT, 16, 24, 36, null );
			case SUNRAY:
				cast();
				aim( Style.LIGHT, spots( second ? 5 : 4, 3, 1 ), 28, 42, 1 );
				return true;
			case SMITE:
				if (i == 0) shield( 40 );
				cut( Style.LIGHT, 2, 130, 28, 42, FxSheet.R_ARCB, Way.ARC );
				return true;
			case ASCENDED:
				if (i == 0) shield( 50 );
				cast();
				aim( Style.LIGHT, rays( pos, 12, i % 2 == 0, i % 2 == 1 ), 28, 42, 0 );
				return true;
			case TRINITY:
				if (i == 0) cut( Style.STEEL, 2, 120, 28, 42, FxSheet.R_ARC, Way.ARC );
				else if (i == 1){
					shield( 50 );
					aim( Style.ROYAL, ring( pos, 1, 1 ), 24, 36, 0 ).fx( FxSheet.R_HIT, Way.MIDDLE, pos, pos ).push( pos, 2 );
				} else return shot( Style.LIGHT, 16, 30, 44, null );
				return true;
			case POWER_OF_MANY: return charge( Style.LIGHT, second ? 4 : 3, 36, 52, 0 );

			// ── 유물수집가 ──
			case RELIC: return relic( i );
			case RELIC_UNLEASH:   //유물의 울림이 겹겹이 퍼져 나감
				if (i == 0) anchor = pos;
				cast();
				aim( Style.GOLD, ring( anchor, 1 + 2 * i, 2 + 2 * i ), 26, 38, 0 );
				return true;
			case RELIC_OVERLOAD:   //유물이 발밑에서 터지고, 조각이 네 갈래로 튐
				cast();
				aim( Style.GOLD, i % 2 == 0 ? ring( e, 0, 1 ) : rays( e, 4, true, true ), 30, 44, 0 );
				return true;
			case RESONANCE:
				if (i == 0) anchor = e;
				aim( Style.ETHER, i == 0 ? ring( anchor, 0, 1 ) : ring( anchor, 2, 3 ), 28, 42, 0 );
				return true;
			case CURATE:
				shield( 80 );
				aim( Style.GOLD, ring( pos, 1, second ? 2 : 1 ), 26, 38, second ? 1 : 0 ).push( pos, 2 );
				return true;

			// ── 뱀파이어 ──
			case GRAIL: {
				ArrayList<Integer> path = line( e, 14 );
				if (path.isEmpty()) return false;
				cast();
				aim( Style.BLOOD, path, 28, 40, 0 ).art( Art.BLOOD_LANCE, pos, end( path ) ).drain( 0.4f ).bleed( 6 );
				return true;
			}
			case BLOOD_DIVE: {
				if (rooted) return false;
				aim( Style.BLOOD, ring( e, 0, 1 ), 32, 46, 0 ).art( Art.BLOOD_SLAM, pos, e ).leap( e ).drain( 0.4f );
				return true;
			}
			case BLOOD_BLADE:
				sweep( i, 3, 110 );
				return true;
			case HEART_PIERCE: {
				ArrayList<Integer> path = line( e, 24 );
				if (path.isEmpty()) return false;
				cast();
				aim( Style.BLOOD, second ? wide( path ) : path, 44, 62, 1 ).art( Art.BLOOD_STAKE, pos, end( path ) ).drain( 0.4f );
				return true;
			}
			case CRIMSON_CROWN:
				mend( HT / 20 );
				if (sprite != null && Dungeon.level.heroFOV[pos]) VampireFX.onBig( sprite, VampireFX.B_AURA, 0.62f, 0.8f );
				cast();
				aim( Style.BLOOD, spots( second ? 6 : 4, 3, 1 ), 28, 42, 1 ).drain( 0.3f );
				return true;
			case LIFELINE:
				if (i < end) sweep( i, 2, 140 );
				else {
					step();
					ArrayList<Integer> path = line( enemy.pos, 4 );
					if (path.isEmpty()) return false;
					aim( Style.BLOOD, path, 36, 52, 0 ).art( Art.BLOOD_THRUST, pos, enemy.pos ).drain( 0.3f );
				}
				return true;

			// ── 정령사 ──
			case FOREST_WAND: case SPIRIT_SURGE: {
				Style s = Random.element( SPIRITS );
				boolean quick = t == Trick.SPIRIT_SURGE;
				cast();
				if ((s == Style.WATER || s == Style.WIND) && shot( s, 14, quick ? 18 : 26, quick ? 28 : 38, streak( s ) )) return true;
				aim( s, ring( e, 0, 1 ), quick ? 18 : 26, quick ? 28 : 38, 0 );
				return true;
			}
			case ENCHANT: {
				Style s = SPIRITS[(i * 2 + (last + 1)) % 4];
				cut( s, 2, 120, 26, 38, arc( s ), Way.ARC );
				return true;
			}
			case CONTRACT:
				return contract( i );
			case SPIRIT_VOLLEY: {
				if (i == 0) anchor = e;
				cast();
				Style s = Random.element( SPIRITS );
				aim( s, i == 0 ? ring( anchor, 2, 2 ) : ring( anchor, 0, 1 ), 28, 42, 0 );
				return true;
			}
			case SPIRIT_KING: {
				Style s = Random.element( SPIRITS );
				cast();
				MageFX.play( FxSheet.CIRCLEL_FIRE, MageFX.floor( pos ) );
				aim( s, ring( e, 0, 3 ), 36, 52, 2 );
				return true;
			}

			// ── 마법 기사 ──
			case CLAY:
				cut( Style.ETHER, 3, 90, 26, 38, FxSheet.A_SLASH, Way.TURN );
				return true;
			case AURORA:
				aim( Style.ETHER, cone( e, 6, 70 ), 34, 50, 1 ).art( Art.AURORA, pos, e );
				return true;
			case FORMS:
				step();
				if (i == 0){
					ArrayList<Integer> path = line( enemy.pos, 4 );
					if (path.isEmpty()) return false;
					aim( Style.ETHER, path, 28, 42, 0 ).fx( FxSheet.N_THRUST, Way.TURN, pos, end( path ) );
				} else if (i == 1) aim( Style.ETHER, ring( enemy.pos, 0, 1 ), 28, 42, 0 ).art( Art.BASH, pos, enemy.pos );
				else aim( Style.ETHER, ring( pos, 1, second ? 2 : 1 ), 28, 42, second ? 1 : 0 ).art( Art.SPIN, pos, pos );
				return true;
			case FLYING:
				if (i == 0){
					ArrayList<Integer> path = line( e, 9 );
					if (path.isEmpty()) return false;
					anchor = end( path );
					cast();
					aim( Style.ETHER, path, 28, 42, 0 ).art( Art.ETHER_BOLT, pos, anchor );
					return true;
				}
				//점토가 꽂힌 자리로 옮겨 가 둘레를 벰
				if (anchor >= 0 && free( anchor )) hop( anchor, true );
				aim( Style.ETHER, ring( pos, 1, 2 ), 28, 42, 1 ).art( Art.SPIN, pos, pos );
				return true;
			case ETHER_ARMOR:
				shield( 90 );
				aim( Style.ETHER, ring( pos, 1, second ? 2 : 1 ), 28, 42, second ? 1 : 0 );
				return true;
			case ETHER_DEEPEN: {
				step();
				ArrayList<Integer> cells = cone( enemy.pos, 3, 110 );
				//같은 자리에 에테르가 한 번 더 메아리침
				ChampionStrike.aim( this, Style.ETHER, cells, 22, 32, 1 );
				aim( Style.STEEL, cells, 26, 38, 0 ).fx( FxSheet.N_ARCB, Way.ARC, pos, enemy.pos );
				return true;
			}

			// ── 테이머·소환사 ──
			case CAPSULE: return charge( Style.STEEL, second ? 2 : 1, 28, 42, 0 );
			case TOME: return charge( Style.VIOLET, second ? 3 : 2, 32, 46, 0 );
			case PACK: return charge( Style.STEEL, second ? 4 : 3, 34, 50, 0 );
			case ARMY: return charge( Style.VIOLET, second ? 4 : 3, 34, 50, 0 );
			case HUNT_CALL: return charge( Style.STEEL, 4, 38, 54, second ? 0 : 1 );
			case ORDER: case STAMPEDE: {
				boolean all = t == Trick.STAMPEDE;
				ArrayList<Integer> path = line( e, all ? 24 : 9 );
				if (path.isEmpty()) return false;
				cast();
				aim( Style.EARTH, all ? wide( path ) : path, all ? 30 : 38, all ? 44 : 56, 1 ).push( pos, 2 ).herd( pos, end( path ) );
				return true;
			}
			case BEAST_RIDE: {
				if (rooted) return false;
				ArrayList<Integer> path = line( e, Dungeon.level.distance( pos, e ) + 3 );
				if (path.isEmpty()) return false;
				aim( Style.EARTH, path, 28, 42, 0 ).push( pos, 1 ).dash( path, false ).herd( pos, end( path ) );
				return true;
			}
			case DIMENSION_GATE: {
				if (i == 0){
					anchor = away( 2, 5 );
					if (anchor == -1) return false;
				}
				if (Dungeon.level.heroFOV[anchor]) VioletRingFX.circle( anchor );
				ArrayList<Integer> path = between( anchor, e, 3 );
				if (path.isEmpty()) return false;
				cast();
				aim( Style.VIOLET, path, 28, 42, 0 ).herd( anchor, end( path ) );
				return true;
			}
			case FORCED_PACT:
				cast();
				if (Dungeon.level.heroFOV[e]) VioletRingFX.circle( e );
				aim( Style.VIOLET, ring( e, 0, second ? 2 : 1 ), 34, 50, 1 ).drain( 0.3f );
				return true;
			case LEGEND_CALL: {
				cast();
				if (Dungeon.level.heroFOV[e]) VioletRingFX.circle( e );
				HashSet<Integer> cells = new HashSet<>( rays( e, 5, true, true ) );
				cells.addAll( ring( e, 0, 1 ) );
				aim( Style.GOLD, cells, 38, 54, 1 ).art( Art.CROSS, e, e );
				return true;
			}

			// ── 도박사·마스터 ──
			case TRUMP:
				cast();
				aim( Style.GOLD, fan( second ? 5 : 3, 26, 10 ), 24, 36, 0 );
				return true;
			case DECK:
				cast();
				switch (Random.Int( 4 )){
					case 0: aim( Style.FIRE, ring( e, 1, 2 ), 28, 42, 0 ); break;                                    //태양
					case 1: aim( Style.BOMB, spots( second ? 4 : 3, 3, 1 ), 30, 44, 1 ); break;                      //탑
					case 2: aim( Style.STAR, rays( e, 4, false, true ), 28, 42, 0 ); break;                          //별
					default: aim( Style.DEATH, rays( e, 4, true, false ), 28, 42, 0 ); break;                        //죽음
				}
				return true;
			case PULL: {
				int stars = Random.chances( new float[]{ 5, 3, second ? 3 : 1.5f } ) + 3;
				shout( Messages.get( DarkShadow.class, "stars", stars ) );
				cast();
				if (stars == 3) aim( Style.ARCANE, ring( e, 0, 1 ), 22, 32, 0 );
				else if (stars == 4) aim( Style.DEATH, rays( e, 4, true, false ), 28, 42, 0 );
				else aim( Style.GOLD, ring( e, 0, 2 ), 38, 54, 1 );
				return true;
			}
			case SLOTS: {
				//릴 셋: 맞은 만큼 자리가 늘어남
				int hits = Random.chances( new float[]{ 3, 4, second ? 4 : 2 } ) + 1;
				cast();
				aim( Style.GOLD, spots( hits + 1, 3, 1 ), 26 + 4 * hits, 38 + 4 * hits, hits == 3 ? 1 : 0 );
				return true;
			}
			case CHIPS: {
				Style s = Random.element( new Style[]{ Style.GOLD, Style.FIRE, Style.ICE, Style.WIND, Style.DEATH } );
				if (s == Style.WIND){
					ArrayList<Integer> path = line( e, 14 );
					if (path.isEmpty()) return false;
					cast();
					aim( s, path, 26, 38, 0 ).push( pos, 2 );
					return true;
				}
				return shot( s, 14, 26, 38, null );
			}
			case ALL_IN:
				if (Random.Int( 3 ) == 0){
					//꽝: 한 턴을 날림
					shout( Messages.get( DarkShadow.class, "bust" ) );
					spend( TICK );
					return true;
				}
				cast();
				aim( Style.GOLD, ring( e, 0, 2 ), 42, 60, 1 );
				return true;
			case FATE_COIN: {
				boolean heads = Random.Int( 2 ) == 0;
				shout( Messages.get( DarkShadow.class, heads ? "heads" : "tails" ) );
				if (!heads) shield( 80 );
				cast();
				if (heads) aim( Style.GOLD, rays( e, 4, true, true ), 34, 50, 1 );
				else aim( Style.ICE, ring( pos, 1, 2 ), 24, 36, 1 );
				return true;
			}
			case SHOWDOWN: {
				//다섯 장의 카드가 둘레에 꽂힘. 마지막은 네 갈래로 펼쳐짐
				cast();
				if (i < end) aim( Style.GOLD, spots( second ? 6 : 5, 3, 1 ), 26, 38, 0 );
				else aim( Style.STEEL, rays( e, 4, true, true ), 34, 50, 0 );
				return true;
			}
			case SHELL_GAME: {
				int to = away( 4, 6 );
				if (to == -1 || rooted) return false;
				int old = pos;
				hop( to, false );
				smoke( old );
				aim( Style.BOMB, ring( old, 0, 1 ), 28, 42, 1 ).hex( Vertigo.class, 3 );
				return true;
			}
			case RATS: return charge( Style.STEEL, 4, 22, 32, 0 );

			case DARK_CUT:
				cut( Style.SHADOW, 3, 100, 26, 38, FxSheet.E_ARC, Way.ARC );
				return true;

			// ── 그림자 스스로의 기술 ──
			case UNDERFOOT: {
				if (i > 0){
					//달아나면 뒤쫓고, 곁에 있으면 이어서 벰
					if (Dungeon.level.distance( pos, e ) >= 3 && rush( Style.SHADOW, 1, true, 26, 38, FxSheet.E_LINES ) != null) return true;
					cut( Style.SHADOW, 2, 130, 26, 38, FxSheet.E_ARC, Way.ARC );
					return true;
				}
				int to = behind();
				if (to == -1 || rooted) return false;
				still = 0;
				pelted = 0;
				sink( to );
				aim( Style.SHADOW, cone( e, 2, 130 ), 30, 44, 0 ).fx( FxSheet.E_ARC, Way.ARC, pos, e );
				return true;
			}
			case SPLIT: {
				ArrayList<Integer> at = rooted ? new ArrayList<Integer>() : posts( second ? 3 : 2 );
				if (at.isEmpty()) return false;
				pelted = 0;
				sink( at.get( 0 ) );
				cast();
				Style s = bolt();
				float k = at.size() == 1 ? 1f : 0.7f;
				for (int from : at){
					ArrayList<Integer> path = between( from, e, 3 );
					int lo = Math.round( 28 * k ), hi = Math.round( 42 * k );
					ChampionStrike c = from == pos ? aim( s, path, lo, hi, 0 ) : ChampionStrike.aim( this, s, path, lo, hi, 0 );
					c.sparse();
					if (s == Style.ARROW) c.art( Art.ARROW, from, end( path ) );
					else c.fx( streak( s ) != null ? streak( s ) : FxSheet.E_LINES, Way.STREAK, from, end( path ) );
					if (from != pos && sprite instanceof DarkShadowSprite && Dungeon.level.heroFOV[from]) ((DarkShadowSprite) sprite).echo( from, e, c );
				}
				return true;
			}
		}
		return false;
	}

	//정령 계약자: 상급 정령 넷이 차례로
	private boolean contract( int i ){
		int e = enemy.pos;
		cast();
		switch (i){
			case 0: {
				ArrayList<Integer> path = line( e, 10 );
				if (path.isEmpty()) return false;
				aim( Style.WATER, path, 24, 36, 0 ).fx( FxSheet.Q_STREAM, Way.STREAK, pos, end( path ) ).push( pos, 1 );
				break;
			}
			case 1: aim( Style.FIRE, ring( e, 0, 1 ), 24, 36, 0 ); break;
			case 2: aim( Style.EARTH, rays( e, 3, true, false ), 24, 36, 0 ); break;
			default: aim( Style.WIND, cone( e, 5, 60 ), 24, 36, 0 ).fx( FxSheet.W_GUST, Way.TURN, pos, e ).push( pos, 2 );
		}
		if (i > 0) shout( Messages.get( i == 1 ? GreaterSpirit.Salamander.class : i == 2 ? GreaterSpirit.Gnome.class : GreaterSpirit.Sylph.class, "name" ) );
		return true;
	}

	//from에서 to를 지나 past칸 더
	private static ArrayList<Integer> between( int from, int to, int past ){
		ArrayList<Integer> out = new ArrayList<>();
		int w = Dungeon.level.width();
		float dx = to % w - from % w, dy = to / w - from / w, len = Math.max( Math.abs( dx ), Math.abs( dy ) );
		if (len == 0) return out;
		for (int k = 1; k <= len + past; k++){
			int c = from % w + Math.round( dx * k / len ) + (from / w + Math.round( dy * k / len )) * w;
			if (!floor( c )) break;
			out.add( c );
		}
		return out;
	}

	// ───── 함께 달려드는 그림자들 ─────

	@Override
	public PhantomRun phantom() {
		if (sprite == null) return null;
		CharSprite look = sprite;
		Trick t = doing();
		if (t == Trick.RATS) look = new RatSprite();
		else if (t != Trick.SHADOW_CLONE && t != Trick.POWER_OF_MANY){
			TamingCapsule cap = TamingCapsule.get();
			ArrayList<Mob> all = cap == null ? new ArrayList<Mob>() : cap.partners();
			if (all.isEmpty()) return null;
			look = Random.element( all ).sprite();
		}
		return t == Trick.POWER_OF_MANY ? new PhantomRun( look ).ghostly( 0xFFF0A0, 0.7f ) : new PhantomRun( look ).ghostly( 0x3A3444, 0.9f );
	}

	// ───── 나타남과 스러짐 ─────

	//영웅의 발밑에서 떨어져 나와 몸을 일으킴
	public void emerge(){
		if (sprite != null){
			sprite.alpha( 0 );
			if (sprite.parent != null) sprite.parent.add( new AlphaTweener( sprite, 1, 0.9f ) );
			sprite.emitter().burst( ShadowParticle.CURSE, 12 );
			CellEmitter.get( pos ).start( ShadowParticle.UP, 0.05f, 16 );
			for (int c : between( Dungeon.hero.pos, pos, 0 )) CellEmitter.get( c ).burst( ShadowParticle.UP, 3 );   //영웅의 발밑에서 이어진 어둠
		}
		Sample.INSTANCE.play( Assets.Sounds.CURSED, 1f, 0.7f );
		awaken();
	}

	@Override
	protected void onSecond() {
		if (sprite != null) sprite.emitter().burst( ShadowParticle.CURSE, 10 );
		Sample.INSTANCE.play( Assets.Sounds.CURSED );
	}

	// ───── 저장 ─────

	@Override
	public void storeInBundle( Bundle b ) {
		super.storeInBundle( b );
		b.put( "tier", tier );
		b.put( "total", total );
		b.put( "stance", stance );
		b.put( "soaked", soaked );
		b.put( "spot", spot );
		b.put( "still", still );
		b.put( "pelted", pelted );
	}

	@Override
	public void restoreFromBundle( Bundle b ) {
		super.restoreFromBundle( b );
		tier = b.getInt( "tier" );
		total = Math.max( 1, b.getInt( "total" ) );
		stance = b.getInt( "stance" );
		soaked = b.getInt( "soaked" );
		spot = b.getInt( "spot" );
		still = b.getFloat( "still" );
		pelted = b.getInt( "pelted" );
	}
}
