/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 특수 전직의 자격 (12-29, 사용자 요청): 기사단장과 마도사가 전직하지 않은 채 왕관을 지닌 보스(드워프 왕, 뒤집힌 던전은 마지막 보스 구)를
 * 쓰러뜨리면 붙음. 그 뒤로는 가면이나 마법서로 검성·대마법사도 고를 수 있음. 보이지 않는 버프
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.AnotherMode;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.items.SchoolGrimoire;
import com.shatteredpixel.shatteredpixeldungeon.items.TengusMask;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;

public class Awakening extends Buff {

	{
		revivePersists = true;
	}

	public static final int GOLD = 0xFFE6A8;

	//이 영웅의 특수 전직 (없으면 null)
	public static HeroSubClass of( Hero hero ){
		return AnotherMode.isKnight( hero ) ? HeroSubClass.SWORD_SAINT : AnotherMode.isMagus( hero ) ? HeroSubClass.GRAND_MAGE : null;
	}

	//지금 특수 전직을 고를 수 있는지. 왕을 지나온 깊이로도 셈 (업데이트 전에 이미 쓰러뜨린 저장)
	public static boolean open( Hero hero ){
		return hero != null && hero.subClass == HeroSubClass.NONE && of( hero ) != null
				&& (hero.buff( Awakening.class ) != null || !InvertedDungeon.on() && Statistics.deepestFloor > 20);
	}

	//왕관을 지닌 보스의 이름
	private static String king(){ return Messages.get( InvertedDungeon.on() ? com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Goo.class : com.shatteredpixel.shatteredpixeldungeon.actors.mobs.DwarfKing.class, "name" ); }

	//왕관을 떨어뜨리는 보스가 쓰러질 때 (DwarfKing.die · InvertedDungeon.bossReward)
	public static void onCrown(){
		Hero hero = Dungeon.hero;
		if (hero == null || !hero.isAlive() || hero.subClass != HeroSubClass.NONE || of( hero ) == null || hero.buff( Awakening.class ) != null) return;
		Buff.affect( hero, Awakening.class );
		//가면이나 마법서를 두고 왔으면 다시 줌
		if (hero.belongings.getItem( TengusMask.class ) == null && hero.belongings.getItem( SchoolGrimoire.class ) == null){
			Heap h = Dungeon.level.drop( AnotherMode.isKnight( hero ) ? new TengusMask() : new SchoolGrimoire(), hero.pos );
			if (h.sprite != null) h.sprite.drop();
		}
		GLog.p( Messages.get( Awakening.class, AnotherMode.isKnight( hero ) ? "knight" : "magus" ) );
		if (hero.sprite != null && hero.sprite.parent != null){
			MageFX.motes( hero.sprite, 24, GOLD );
			hero.sprite.flash();
		}
		Sample.INSTANCE.play( Assets.Sounds.MASTERY, 1f, 0.8f );
	}

	//가면과 마법서의 설명 끝에 붙는 한 줄
	public static String hint( Hero hero ){
		if (hero == null || hero.subClass != HeroSubClass.NONE || of( hero ) == null) return "";
		String who = AnotherMode.isKnight( hero ) ? "knight" : "magus";
		return "\n\n" + (open( hero ) ? Messages.get( Awakening.class, "open_" + who ) : Messages.get( Awakening.class, "hint_" + who, king() ));
	}

	@Override
	public boolean act(){
		spend( TICK * 100 );
		return true;
	}
}
