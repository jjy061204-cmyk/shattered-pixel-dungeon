/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 대마법사의 마법서 (12-25): 마도사가 10층의 갇힌 대마법사를 쓰러뜨리면 얻음. 읽고 학파 하나를 골라 전직
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items;

import com.shatteredpixel.shatteredpixeldungeon.AnotherMode;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Awakening;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Mana;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.School;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.journal.Catalog;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndSchools;
import com.watabou.noosa.audio.Sample;

import java.util.ArrayList;

public class SchoolGrimoire extends Item {

	private static final String AC_STUDY = "STUDY";

	{
		stackable = false;
		image = ItemSpriteSheet.SCHOOL_GRIMOIRE;
		defaultAction = AC_STUDY;
		unique = true;
		bones = false;
	}

	@Override
	public ArrayList<String> actions( Hero hero ){
		ArrayList<String> actions = super.actions( hero );
		actions.add( AC_STUDY );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ){
		super.execute( hero, action );
		if (action.equals( AC_STUDY )){
			if (!AnotherMode.isMagus( hero )) GLog.w( Messages.get( this, "not_magus" ) );
			else if (hero.subClass != HeroSubClass.NONE) GLog.w( Messages.get( this, "already" ) );
			else GameScene.show( new WndSchools( this, hero ) );
		}
	}

	//학파를 익힘
	public static void learn( Hero hero, School school, Item source ){
		if (hero.subClass != HeroSubClass.NONE) return;
		source.detach( hero.belongings.backpack );
		Catalog.countUse( source.getClass() );
		hero.spend( Actor.TICK );
		hero.busy();
		hero.subClass = school.sub;
		Talent.initSubclassTalents( hero );
		Mana m = Mana.of( hero );
		if (m != null) m.gain( m.max() );
		MageFX.preload( school );
		hero.sprite.operate( hero.pos );
		Sample.INSTANCE.play( Assets.Sounds.MASTERY );
		MageFX.circle( hero.sprite, school );
		MageFX.motes( hero.sprite, 14, school.color );
		GLog.p( Messages.get( SchoolGrimoire.class, "learned", school.sub.title() ) );
	}

	//특수 전직의 자격 (12-29)
	@Override public String desc(){ return super.desc() + Awakening.hint( Dungeon.hero ); }
	@Override public ItemSprite.Glowing glowing(){ return Awakening.open( Dungeon.hero ) ? new ItemSprite.Glowing( Awakening.GOLD, 0.8f ) : null; }

	@Override public boolean isUpgradable(){ return false; }
	@Override public boolean isIdentified(){ return true; }
	@Override public int value(){ return 0; }
}
