/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 마도사의 마법 목록 (12-25): 무색 마법 넷은 처음부터, 학파 마법 넷은 전직한 뒤 레벨에 따라, 그 위 넷은 보스를 처치할 때마다 둘씩 (12-26, 사용자 요청)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Mana;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.MagusTalents;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.watabou.noosa.Image;

import java.util.ArrayList;

//피해는 { 최소 기본, 최소 강화당, 최대 기본, 최대 강화당 } — 마도서의 강화 수치를 따름. 피해가 없는 마법은 null
public enum MageSpell {

	//무색 마법
	MISSILE ( null, 0, 5,  Aim.BOLT,  99, new float[]{ 2, 1f, 8, 2f } ),
	SLASH   ( null, 0, 8,  Aim.ENEMY, 4,  new float[]{ 3, 1.2f, 10, 2.3f } ),
	ARMOR   ( null, 0, 10, Aim.SELF,  0,  null ),
	BLINK   ( null, 0, 10, Aim.EMPTY, 4,  null ),

	//화염학파
	FIREBALL    ( School.FIRE, 0, 10, Aim.BOLT, 99, new float[]{ 3, 1.3f, 11, 2.7f } ),
	FLAME_BREATH( School.FIRE, 1, 9,  Aim.CONE, 4,  new float[]{ 2, 1f, 8, 2.2f } ),
	FIRE_WALL   ( School.FIRE, 2, 14, Aim.AREA, 6,  new float[]{ 1, 0.5f, 4, 1f } ),
	METEOR      ( School.FIRE, 3, 30, Aim.AREA, 8,  new float[]{ 8, 3f, 20, 5f } ),

	//빙결학파
	ICE_LANCE   ( School.ICE, 0, 9,  Aim.BOLT, 99, new float[]{ 4, 1.4f, 12, 2.7f } ),
	FROST_NOVA  ( School.ICE, 1, 12, Aim.SELF, 2,  new float[]{ 2, 1f, 7, 2f } ),
	FREEZE      ( School.ICE, 2, 16, Aim.ENEMY, 6, new float[]{ 1, 0.5f, 5, 1f } ),
	BLIZZARD    ( School.ICE, 3, 30, Aim.AREA, 8,  new float[]{ 2, 0.8f, 6, 1.5f } ),

	//뇌전학파
	CHAIN       ( School.STORM, 0, 10, Aim.ENEMY, 7, new float[]{ 3, 1.3f, 10, 2.5f } ),
	STORM_ORB   ( School.STORM, 1, 12, Aim.AREA, 6,  new float[]{ 1, 0.6f, 5, 1.4f } ),
	STATIC_VEIL ( School.STORM, 2, 14, Aim.SELF, 0,  new float[]{ 2, 0.7f, 6, 1.5f } ),
	JUDGMENT    ( School.STORM, 3, 30, Aim.SELF, 0,  new float[]{ 5, 2f, 15, 4.2f } ),

	//대지학파
	BOULDER     ( School.EARTH, 0, 9,  Aim.BOLT, 99, new float[]{ 4, 1.5f, 12, 2.7f } ),
	EARTH_GRASP ( School.EARTH, 1, 11, Aim.AREA, 6,  new float[]{ 1, 1f, 6, 1.8f } ),
	STONE_ARMOR ( School.EARTH, 2, 15, Aim.SELF, 0,  null ),
	EARTHQUAKE  ( School.EARTH, 3, 30, Aim.SELF, 4,  new float[]{ 5, 2f, 14, 4f } ),

	//강철학파: 방어력의 영향을 받는 대신 마법 저항을 받지 않음
	BLADE_VOLLEY( School.STEEL, 0, 10, Aim.ENEMY, 7, new float[]{ 2, 0.7f, 6, 1.3f } ),
	STEEL_SKIN  ( School.STEEL, 1, 12, Aim.SELF, 0,  null ),
	BLADE_RING  ( School.STEEL, 2, 16, Aim.SELF, 1,  new float[]{ 3, 0.9f, 8, 1.8f } ),
	SWORD_RAIN  ( School.STEEL, 3, 30, Aim.AREA, 8,  new float[]{ 8, 2.7f, 21, 5f } ),

	//폭풍학파
	WIND_BLADE  ( School.WIND, 0, 8,  Aim.BOLT, 7,  new float[]{ 2, 1.1f, 9, 2.3f } ),
	GUST        ( School.WIND, 1, 9,  Aim.CONE, 3,  new float[]{ 1, 0.5f, 4, 1.2f } ),
	WIND_WALK   ( School.WIND, 2, 12, Aim.SELF, 0,  null ),
	TYPHOON     ( School.WIND, 3, 30, Aim.AREA, 8,  new float[]{ 5, 2.1f, 14, 4f } ),

	//성좌의 탑: 바닥에 별을 띄우고, 이어서 치거나 거두거나 터뜨림 (MageCast.Constellation)
	STARFALL    ( School.STAR, 0, 9,  Aim.AREA, 8,  new float[]{ 3, 1.2f, 9, 2.3f } ),
	STAR_LINK   ( School.STAR, 1, 12, Aim.SELF, 0,  new float[]{ 2, 1f, 8, 2.1f } ),
	STAR_VEIL   ( School.STAR, 2, 10, Aim.SELF, 0,  null ),
	SUPERNOVA   ( School.STAR, 3, 28, Aim.SELF, 0,  new float[]{ 6, 2.5f, 17, 4.5f } ),

	//월식 결사: 해로운 효과를 겹쳐 걸수록 강해짐 (MageCast.curses)
	SHADE_HAND  ( School.ECLIPSE, 0, 9,  Aim.ENEMY, 7, new float[]{ 3, 1.2f, 10, 2.4f } ),
	LIFE_DRAIN  ( School.ECLIPSE, 1, 12, Aim.ENEMY, 6, new float[]{ 3, 1.1f, 9, 2.2f } ),
	DREAD_WHISPER( School.ECLIPSE, 2, 15, Aim.SELF, 3, null ),
	ECLIPSE     ( School.ECLIPSE, 3, 30, Aim.AREA, 8,  new float[]{ 6, 2.4f, 17, 4.4f } ),

	//상급 마법 (학파마다 4~7번, 쓰는 곳은 MageArts): 보스를 셋째 처치하면 4·5번, 넷째 처치하면 6·7번
	DETONATE    ( School.FIRE, 4, 14, Aim.ENEMY, 8, new float[]{ 6, 2.1f, 15, 3.7f } ),
	FLAME_CLOAK ( School.FIRE, 5, 16, Aim.SELF, 1,  new float[]{ 2, 0.7f, 6, 1.5f } ),
	INFERNO     ( School.FIRE, 6, 28, Aim.SELF, 3,  new float[]{ 7, 2.7f, 19, 4.6f } ),
	PHOENIX     ( School.FIRE, 7, 34, Aim.BOLT, 10, new float[]{ 10, 3.5f, 25, 6f } ),

	ICICLE      ( School.ICE, 4, 14, Aim.AREA, 8,   new float[]{ 6, 2.2f, 16, 3.8f } ),
	FROST_ARMOR ( School.ICE, 5, 15, Aim.SELF, 0,   null ),
	GLACIER     ( School.ICE, 6, 28, Aim.BOLT, 8,   new float[]{ 7, 2.7f, 19, 4.6f } ),
	ABSOLUTE_ZERO( School.ICE, 7, 34, Aim.SELF, 3,  new float[]{ 8, 3f, 22, 5.3f } ),

	THUNDER_MARK( School.STORM, 4, 12, Aim.ENEMY, 8, new float[]{ 3, 1.1f, 9, 2.1f } ),
	OVERCHARGE  ( School.STORM, 5, 14, Aim.SELF, 0,  new float[]{ 2, 0.9f, 7, 1.8f } ),
	THUNDER_SPEAR( School.STORM, 6, 26, Aim.BOLT, 10, new float[]{ 9, 3.1f, 23, 5.4f } ),
	THUNDERCLOUD( School.STORM, 7, 32, Aim.AREA, 8,  new float[]{ 4, 1.5f, 12, 2.8f } ),

	STONE_SPIKES( School.EARTH, 4, 13, Aim.BOLT, 6,  new float[]{ 6, 2.1f, 15, 3.7f } ),
	QUICKSAND   ( School.EARTH, 5, 14, Aim.AREA, 7,  new float[]{ 1, 0.5f, 4, 1f } ),
	LANDSLIDE   ( School.EARTH, 6, 28, Aim.CONE, 5,  new float[]{ 8, 3f, 21, 4.9f } ),
	STONE_GIANT ( School.EARTH, 7, 34, Aim.EMPTY, 4, new float[]{ 4, 1.4f, 12, 2.8f } ),

	IRON_CHAIN  ( School.STEEL, 4, 12, Aim.ENEMY, 7, new float[]{ 5, 1.7f, 13, 3.2f } ),
	BLADE_FAN   ( School.STEEL, 5, 13, Aim.CONE, 4,  new float[]{ 5, 1.6f, 13, 3f } ),
	GREATSWORD  ( School.STEEL, 6, 28, Aim.AREA, 8,  new float[]{ 11, 3.6f, 26, 6.1f } ),
	BLADE_STORM ( School.STEEL, 7, 34, Aim.SELF, 2,  new float[]{ 4, 1.3f, 12, 2.6f } ),

	UPDRAFT     ( School.WIND, 4, 13, Aim.ENEMY, 7,  new float[]{ 6, 2.1f, 15, 3.7f } ),
	WIND_GUARD  ( School.WIND, 5, 14, Aim.SELF, 0,   null ),
	THOUSAND_CUTS( School.WIND, 6, 28, Aim.AREA, 8,  new float[]{ 2, 0.9f, 7, 1.8f } ),
	STORM_EYE   ( School.WIND, 7, 34, Aim.SELF, 3,   new float[]{ 3, 1.2f, 9, 2.4f } ),

	STAR_VOLLEY ( School.STAR, 4, 13, Aim.SELF, 6,   new float[]{ 3, 1f, 8, 1.9f } ),
	NEBULA      ( School.STAR, 5, 15, Aim.AREA, 8,   new float[]{ 1, 0.6f, 5, 1.2f } ),
	PENTAGRAM   ( School.STAR, 6, 26, Aim.AREA, 8,   new float[]{ 6, 2.3f, 16, 3.9f } ),
	BLACK_HOLE  ( School.STAR, 7, 32, Aim.AREA, 8,   new float[]{ 8, 3f, 22, 5.2f } ),

	CONTAGION   ( School.ECLIPSE, 4, 12, Aim.ENEMY, 7, new float[]{ 4, 1.5f, 12, 2.8f } ),
	SHADE_VEIL  ( School.ECLIPSE, 5, 16, Aim.SELF, 0, null ),
	SOUL_REAP   ( School.ECLIPSE, 6, 26, Aim.CONE, 3, new float[]{ 8, 3f, 22, 5.2f } ),
	LONG_NIGHT  ( School.ECLIPSE, 7, 34, Aim.SELF, 0, new float[]{ 5, 1.9f, 14, 3.6f } ),

	//수류학파 (12-26): 적을 휩쓸어 옮기고 바닥을 물로 적심. 물 위에 서 있으면 마나를 덜 씀. 나중에 더한 학파라 여덟을 표 끝에 둠
	WATER_JET   ( School.WATER, 0, 9,  Aim.BOLT, 99, new float[]{ 3, 1.3f, 11, 2.6f } ),
	SURGE       ( School.WATER, 1, 12, Aim.CONE, 4,  new float[]{ 3, 1.1f, 9, 2.2f } ),
	CLEANSE     ( School.WATER, 2, 14, Aim.SELF, 0,  null ),
	TIDAL_WAVE  ( School.WATER, 3, 30, Aim.CONE, 7,  new float[]{ 6, 2.4f, 17, 4.3f } ),
	BUBBLE      ( School.WATER, 4, 14, Aim.ENEMY, 7, new float[]{ 6, 2.2f, 16, 3.8f } ),
	WATER_CLONE ( School.WATER, 5, 15, Aim.EMPTY, 5, new float[]{ 4, 1.4f, 12, 2.8f } ),
	MAELSTROM   ( School.WATER, 6, 28, Aim.AREA, 8,  new float[]{ 2, 0.9f, 7, 1.9f } ),
	WATER_DRAGON( School.WATER, 7, 34, Aim.ENEMY, 8, new float[]{ 9, 3.2f, 23, 5.5f } ),

	//월광학파 (12-29, 쓰는 곳은 MageMoon): 달의 위상에 따라 달라짐
	MOON_BLADE  ( School.MOON, 0, 9,  Aim.BOLT, 6,   new float[]{ 2, 1f, 9, 2.1f } ),
	MOON_HALO   ( School.MOON, 1, 12, Aim.SELF, 2,   new float[]{ 3, 1.1f, 9, 2.1f } ),
	LULLABY     ( School.MOON, 2, 15, Aim.AREA, 7,   null ),
	MOONFALL    ( School.MOON, 3, 30, Aim.AREA, 8,   new float[]{ 8, 2.8f, 20, 4.7f } ),
	SILVER_MIRROR( School.MOON, 4, 14, Aim.SELF, 0,  new float[]{ 5, 1.8f, 13, 3.3f } ),
	FULL_MOON   ( School.MOON, 5, 15, Aim.SELF, 0,   null ),
	TWIN_MOON   ( School.MOON, 6, 26, Aim.ENEMY, 8,  new float[]{ 6, 2.4f, 17, 4.1f } ),
	MOON_SONATA ( School.MOON, 7, 34, Aim.SELF, 5,   new float[]{ 3, 1.1f, 9, 2.2f } ),

	//태양학파 (12-29, MageSun): 작은 태양을 키움
	SUNBEAM     ( School.SUN, 0, 9,  Aim.BOLT, 99,   new float[]{ 3, 1.2f, 10, 2.4f } ),
	SUN_FLARE   ( School.SUN, 1, 12, Aim.SELF, 2,    new float[]{ 2, 1f, 8, 2f } ),
	SUN_EMBRACE ( School.SUN, 2, 14, Aim.SELF, 0,    null ),
	SUNBURST    ( School.SUN, 3, 30, Aim.AREA, 8,    new float[]{ 7, 2.6f, 18, 4.5f } ),
	SUNSPOT     ( School.SUN, 4, 13, Aim.ENEMY, 8,   new float[]{ 6, 2.2f, 17, 4f } ),
	HIGH_NOON   ( School.SUN, 5, 15, Aim.SELF, 0,    null ),
	PROMINENCE  ( School.SUN, 6, 28, Aim.SELF, 4,    new float[]{ 7, 2.7f, 19, 4.6f } ),
	SECOND_SUN  ( School.SUN, 7, 34, Aim.AREA, 8,    new float[]{ 4, 1.4f, 11, 2.7f } ),

	//배틀메이지 (12-29, MageBattle): 붙어서 쓰는 마법
	MANA_STRIKE ( School.BATTLE, 0, 8,  Aim.ENEMY, 1, new float[]{ 5, 1.6f, 13, 3f } ),
	FLASH_DASH  ( School.BATTLE, 1, 10, Aim.ENEMY, 5, new float[]{ 3, 1.2f, 10, 2.4f } ),
	BATTLE_TRANCE( School.BATTLE, 2, 14, Aim.SELF, 0, null ),
	ARCANE_WHIRL( School.BATTLE, 3, 28, Aim.SELF, 2,  new float[]{ 8, 2.8f, 20, 4.7f } ),
	RISING_BLOW ( School.BATTLE, 4, 13, Aim.ENEMY, 1, new float[]{ 7, 2.4f, 18, 4.1f } ),
	MANA_MAIL   ( School.BATTLE, 5, 15, Aim.SELF, 0,  null ),
	METEOR_DIVE ( School.BATTLE, 6, 28, Aim.EMPTY, 5, new float[]{ 8, 2.8f, 20, 4.7f } ),
	MANA_FLURRY ( School.BATTLE, 7, 34, Aim.ENEMY, 1, new float[]{ 3, 1f, 8, 1.7f } ),

	//대마법사의 전용 마법 (12-29, MageGrand): 원소 구슬 다섯을 한꺼번에 터뜨림
	COLLAPSE    ( School.GRAND, 0, 40, Aim.AREA, 8,  new float[]{ 14, 4.5f, 34, 8.5f } ),

	//새 무색 마법 (12-29 밤, 사용자 요청, MageFree). 무색 마법의 order는 익히는 레벨. 앞의 셋은 모든 마도사, 뒤의 셋은 대마법사만
	PULSE       ( null, 5, 9,  Aim.SELF, 1,  new float[]{ 2, 0.8f, 7, 1.7f } ),
	MAGE_HAND   ( null, 9, 8,  Aim.AREA, 8,  null ),
	SENSE       ( null, 13, 14, Aim.SELF, 0, null ),
	ARCANE_RAY  ( null, 0, 22, Aim.BOLT, 99, new float[]{ 7, 2.5f, 18, 4.3f } ),
	QUICKEN     ( null, 0, 20, Aim.SELF, 0,  null ),
	SPELL_WARD  ( null, 0, 16, Aim.SELF, 0,  null );

	//조준: 날아가는 것 · 보이는 적 하나 · 빈 자리 · 부채꼴 · 자리(그 둘레) · 자신
	public enum Aim { BOLT, ENEMY, EMPTY, CONE, AREA, SELF }

	//학파 마법을 배우는 레벨 (0·1번은 전직하자마자)
	public static final int[] LEARN = { 0, 0, 15, 20 };

	//상급 마법에 필요한 처치한 보스의 수 (4·5번, 6·7번)
	public static final int[] BOSSES = { 3, 4 };

	//아이콘 그림 (interfaces/mage_spells.png): 한 칸 20x20, 한 줄에 열 칸, 아래 열한 줄은 바탕 없는 것
	private static final int ICON = 20, ICON_COLS = 10, ICON_PLAIN = 220;

	public final School school;
	public final int order, baseCost, range;
	public final Aim aim;
	private final float[] dmg;

	MageSpell( School school, int order, int cost, Aim aim, int range, float[] dmg ){
		this.school = school;
		this.order = order;
		this.baseCost = cost;
		this.aim = aim;
		this.range = range;
		this.dmg = dmg;
	}

	//tile: 학파 빛깔 바탕이 깔린 것 (마법 창). 거짓이면 그림만 (행동 버튼)
	public Image icon( boolean tile ){
		Image im = new Image( Assets.Interfaces.MAGE_SPELLS );
		im.frame( ordinal() % ICON_COLS * ICON, ordinal() / ICON_COLS * ICON + (tile ? 0 : ICON_PLAIN), ICON, ICON );
		return im;
	}

	public int color(){ return school == null ? 0x6CC8FF : school.color; }

	public String title(){ return Messages.get( MageSpell.class, name().toLowerCase( java.util.Locale.ENGLISH ) ); }

	//대마법사만 쓰는 마법인지
	public boolean grandOnly(){ return this == COLLAPSE || this == ARCANE_RAY || this == QUICKEN || this == SPELL_WARD; }

	//배울 수 있는 마법인지 (학파가 맞는지). 대마법사는 학파마다 새겨 둔 둘만 (MageGrand)
	public boolean owned( Hero hero ){
		if (grandOnly()) return MageGrand.is( hero );
		return school == null || school.knownBy( hero ) && (!MageGrand.is( hero ) || MageGrand.engraved( hero, this ));
	}

	public boolean advanced(){ return school != null && order >= 4; }
	public int learnLevel(){ return school == null ? order : advanced() ? 0 : LEARN[order]; }
	public int needBosses(){ return advanced() ? BOSSES[(order - 4) / 2] : 0; }

	public boolean learned( Hero hero ){ return owned( hero ) && reached( hero ); }

	//레벨과 처치한 보스가 모자라지 않은지
	public boolean reached( Hero hero ){ return hero.lvl >= learnLevel() && (!advanced() || Mana.bosses( hero ) >= needBosses()); }

	public int cost( Hero hero ){
		return MagusTalents.cost( hero, this );
	}

	//월광학파의 상현달: 사거리 +1
	public int range( Hero hero ){
		return range > 0 && range < 99 && aim != Aim.SELF ? range + MageMoon.extraRange( hero ) : range;
	}

	//벽까지 곧게 뻗어 줄 위의 적을 모두 꿰뚫는 마법
	public boolean piercing(){ return this == WIND_BLADE || this == MOON_BLADE || this == ARCANE_RAY || aim == Aim.BOLT && advanced(); }

	public boolean damaging(){ return dmg != null; }

	public int min( int lvl ){ return Math.max( 1, Math.round( dmg[0] + dmg[1] * lvl ) ); }
	public int max( int lvl ){ return Math.max( min( lvl ), Math.round( dmg[2] + dmg[3] * lvl ) ); }

	//예전 저장의 마법 이름 (12-26에 바뀐 마법은 그 자리를 이은 마법으로)
	public static MageSpell load( String name ){
		switch (name){
			case "FLASH_STEP": return STORM_ORB;
			case "STAR_RIVER": return STAR_LINK;
			case "STAR_GUIDE": return STAR_VEIL;
			case "CLOCK_HAND": return SHADE_HAND;
			case "TIME_RIFT":  return LIFE_DRAIN;
			case "REWIND":     return DREAD_WHISPER;
			case "TIME_STOP":  return ECLIPSE;
		}
		for (MageSpell s : values()) if (s.name().equals( name )) return s;
		return MISSILE;
	}

	public String desc( Hero hero, int lvl ){
		String k = name().toLowerCase( java.util.Locale.ENGLISH ) + "_desc";
		if (this == ARMOR)            return Messages.get( MageSpell.class, k, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ManaArmor.power( hero ) );
		if (this == BLINK)            return Messages.get( MageSpell.class, k, range( hero ), MageCast.blinkCooldown( hero ) );
		if (this == STONE_ARMOR)      return Messages.get( MageSpell.class, k, MageCast.stoneArmor( lvl ) );
		if (this == STEEL_SKIN)       return Messages.get( MageSpell.class, k, Math.round( 100 * MageCast.SteelSkin.REDUCTION ), (int) MageCast.SteelSkin.DURATION );
		if (this == WIND_WALK)        return Messages.get( MageSpell.class, k, (int) MageCast.WIND_WALK_TURNS );
		if (this == STORM_ORB)        return Messages.get( MageSpell.class, k, min( lvl ), max( lvl ), MageCast.StormOrb.TURNS );
		if (this == STARFALL)         return Messages.get( MageSpell.class, k, min( lvl ), max( lvl ), MageCast.Constellation.LIFE );
		if (this == STAR_VEIL)        return Messages.get( MageSpell.class, k, MageCast.starVeil( lvl ) );
		if (this == FROST_ARMOR)      return Messages.get( MageSpell.class, k, MageArts.frostArmor( lvl ) );
		if (this == STONE_GIANT)      return Messages.get( MageSpell.class, k, min( lvl ), max( lvl ), MageArts.StoneGiant.health( lvl ) );
		if (this == CLEANSE)          return Messages.get( MageSpell.class, k, MageCast.cleanseShield( lvl ) );
		if (this == WATER_CLONE)      return Messages.get( MageSpell.class, k, min( lvl ), max( lvl ), MageArts.WaterClone.health( lvl ) );
		if (this == WATER_DRAGON)     return Messages.get( MageSpell.class, k, min( lvl ), max( lvl ), MageArts.dragonShield( lvl ) );
		if (this == FULL_MOON)        return Messages.get( MageSpell.class, k, MageMoon.HOLD_SPELLS );
		if (this == SILVER_MIRROR)    return Messages.get( MageSpell.class, k, min( lvl ), max( lvl ), MageMoon.Mirrors.COUNT );
		if (this == SUN_EMBRACE)      return Messages.get( MageSpell.class, k, MageSun.embraceShield( lvl ) );
		if (this == SECOND_SUN)       return Messages.get( MageSpell.class, k, min( lvl ), max( lvl ), MageSun.SecondSun.TURNS );
		if (this == COLLAPSE)         return Messages.get( MageSpell.class, k, min( lvl ), max( lvl ), MageGrand.ORBS );
		if (this == PULSE)            return Messages.get( MageSpell.class, k, min( lvl ), max( lvl ), MageFree.PUSH );
		if (this == MAGE_HAND)        return Messages.get( MageSpell.class, k, range( hero ) );
		if (this == SENSE)            return Messages.get( MageSpell.class, k, (int) MageFree.SENSE_TURNS, MageFree.SENSE_RANGE );
		if (this == QUICKEN)          return Messages.get( MageSpell.class, k, MageFree.QUICK_SPELLS, MageFree.QUICK_TURNS );
		if (this == SPELL_WARD)       return Messages.get( MageSpell.class, k, (int) MageFree.WARD_TURNS, Math.round( 100 * MageFree.WARD_BLOCK ) );
		if (dmg == null)              return Messages.get( MageSpell.class, k );
		return Messages.get( MageSpell.class, k, min( lvl ), max( lvl ) );
	}

	//이 영웅이 익힐 수 있는 무색 마법 (대마법사면 만상 붕괴까지)
	public static ArrayList<MageSpell> colorless( Hero hero ){
		ArrayList<MageSpell> l = new ArrayList<>();
		for (MageSpell s : values()) if ((s.school == null || s == COLLAPSE) && s.owned( hero )) l.add( s );
		if (l.remove( COLLAPSE )) l.add( COLLAPSE );
		return l;
	}

	//advanced: 상급 마법 넷인지
	public static ArrayList<MageSpell> ofSchool( School school, boolean advanced ){
		ArrayList<MageSpell> l = new ArrayList<>();
		if (school != null) for (MageSpell s : values()) if (s.school == school && s.advanced() == advanced) l.add( s );
		return l;
	}
}
