/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 막대 장인의 부품 (12-28): 기본 마법 막대 13종을 자루(베이스)·장식·마법으로 나눔
 *  자루 = 마법이 나가는 모양, 장식 = 보조 효과(여덟 종만 있음), 마법 = 닿은 적에게 일어나는 일
 *  차례는 원작 그림 차례이고 저장·그림(sprites/items_craft.png)에 쓰이므로 바꾸지 말 것
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.wands;

import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.watabou.utils.Reflection;

public enum WandPart {

	MISSILE       ( WandOfMagicMissile.class,   1, MagicMissile.MAGIC_MISSILE, MagicMissile.MAGIC_MISS_CONE, 0xFFFFFF ),
	FIRE          ( WandOfFireblast.class,      2, MagicMissile.FIRE,          MagicMissile.FIRE_CONE,       0xFF8030 ),
	FROST         ( WandOfFrost.class,          0, MagicMissile.FROST,         MagicMissile.FROST_CONE,      0x88CCFF ),
	LIGHTNING     ( WandOfLightning.class,      3, MagicMissile.SPARK_CONE,    MagicMissile.SPARK_CONE,      0xFFFF90 ),
	DISINTEGRATION( WandOfDisintegration.class, 0, MagicMissile.PURPLE_CONE,   MagicMissile.PURPLE_CONE,     0xA060FF ),
	PRISM         ( WandOfPrismaticLight.class, 0, MagicMissile.RAINBOW,       MagicMissile.RAINBOW_CONE,    0xFFF4E0 ),
	CORROSION     ( WandOfCorrosion.class,      0, MagicMissile.CORROSION,     MagicMissile.CORROSION_CONE,  0xD88848 ),
	EARTH         ( WandOfLivingEarth.class,    4, MagicMissile.EARTH,         MagicMissile.EARTH_CONE,      0xC89840 ),
	BLAST         ( WandOfBlastWave.class,      5, MagicMissile.FORCE,         MagicMissile.FORCE_CONE,      0xC8D0E0 ),
	CORRUPTION    ( WandOfCorruption.class,     6, MagicMissile.SHADOW,        MagicMissile.SHADOW_CONE,     0x9048D0 ),
	WARDING       ( WandOfWarding.class,        0, MagicMissile.WARD,          MagicMissile.WARD_CONE,       0xC040FF ),
	REGROWTH      ( WandOfRegrowth.class,       7, MagicMissile.FOLIAGE,       MagicMissile.FOLIAGE_CONE,    0x70D060 ),
	TRANSFUSION   ( WandOfTransfusion.class,    8, MagicMissile.BLOOD_CONE,    MagicMissile.BLOOD_CONE,      0xE83858 );

	public final Class<? extends Wand> wand;
	public final int ornament;         //장식 그림 번호 (0이면 장식이 없는 막대)
	public final int bolt, cone, color;

	WandPart( Class<? extends Wand> wand, int ornament, int bolt, int cone, int color ){
		this.wand = wand;
		this.ornament = ornament;
		this.bolt = bolt;
		this.cone = cone;
		this.color = color;
	}

	public boolean hasOrnament(){
		return ornament > 0;
	}

	//이 막대에서 나온 부품 (기본 막대가 아니면 null)
	public static WandPart of( Wand w ){
		if (w == null) return null;
		for (WandPart p : values()) if (p.wand == w.getClass()) return p;
		return null;
	}

	private String text( String kind ){
		return Messages.get( WandPart.class, kind + "_" + name().toLowerCase( java.util.Locale.ENGLISH ) );
	}

	public String baseName(){ return text( "base" ); }
	public String baseWord(){ return text( "word" ); }          //막대 이름 앞에 붙는 말
	public String ornamentName(){ return text( "orn" ); }
	public String magicName(){ return text( "magic" ); }
	public String baseDesc(){ return text( "base_desc" ); }
	public String ornamentDesc(){ return text( "orn_desc" ); }
	public String magicDesc(){ return text( "magic_desc" ); }

	//피해의 종류를 가를 때 쓰는 원래 막대 (면역·저항이 원래 막대와 같게)
	private Wand sample = null;
	public Wand sample(){
		if (sample == null) sample = Reflection.newInstance( wand );
		return sample;
	}
}
