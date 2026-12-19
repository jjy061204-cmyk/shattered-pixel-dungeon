/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 물건
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invulnerability;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.SpellSprite;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;

//미니 앙크: 가방에 있으면 쓰러질 때 저절로 부서지며 최대 체력 20%로 되살림 (원작 앙크보다 먼저, 물건은 잃지 않음)
public class MiniAnkh extends Item {

	{
		image = ItemSpriteSheet.MINI_ANKH;
		stackable = true;
		bones = false;
	}

	public static boolean tryRevive( Hero hero ){
		MiniAnkh a = hero.belongings.getItem( MiniAnkh.class );
		if (a == null) return false;
		//한 층에서 한 번만 (같은 층에서 또 쓰러지면 듣지 않음)
		Spent sp = hero.buff( Spent.class );
		if (sp != null && sp.depth == Dungeon.depth) return false;
		a.detach( hero.belongings.backpack );
		hero.interrupt();
		hero.HP = Math.max( 1, Math.round( hero.HT * 0.2f ) );
		Buff.prolong( hero, Invulnerability.class, 2f );
		SpellSprite.show( hero, SpellSprite.ANKH );
		GameScene.flash( 0x80FFE080 );
		Sample.INSTANCE.play( Assets.Sounds.TELEPORT );
		GLog.w( Messages.get( MiniAnkh.class, "revive" ) );
		Buff.affect( hero, Spent.class ).depth = Dungeon.depth;
		return true;
	}

	//이 층에서 미니 앙크를 이미 썼음
	public static class Spent extends com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff {
		{ type = buffType.NEUTRAL; revivePersists = true; }
		public int depth = -1;
		@Override public boolean act() {
			if (depth != Dungeon.depth) detach();
			spend( TICK );
			return true;
		}
		@Override public int icon() { return depth == Dungeon.depth ? BuffIndicator.ANKH : BuffIndicator.NONE; }
		@Override public void tintIcon( com.watabou.noosa.Image icon ) { icon.hardlight( 0.5f, 0.45f, 0.4f ); }
		@Override public String name() { return Messages.get( MiniAnkh.class, "spent_name" ); }
		@Override public String desc() { return Messages.get( MiniAnkh.class, "spent_desc" ); }
		@Override public void storeInBundle( com.watabou.utils.Bundle b ) { super.storeInBundle( b ); b.put( "depth", depth ); }
		@Override public void restoreFromBundle( com.watabou.utils.Bundle b ) { super.restoreFromBundle( b ); depth = b.getInt( "depth" ); }
	}

	@Override
	public boolean isUpgradable() { return false; }

	@Override
	public boolean isIdentified() { return true; }

	@Override
	public int value() { return 100 * quantity; }
}
