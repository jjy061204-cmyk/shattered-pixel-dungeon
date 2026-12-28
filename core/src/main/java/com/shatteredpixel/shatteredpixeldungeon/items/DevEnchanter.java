/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 테스터 도구: 원하는 마법부여·상형문자·저주를 골라 부여하는 주문서 (12-29, 개발자 상자의 주문서 분류 맨 앞)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Belongings;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.Enchanting;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.items.bags.Bag;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.exotic.ScrollOfEnchantment;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndBag;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndDevEnchant;
import com.watabou.noosa.audio.Sample;

import java.util.ArrayList;

public class DevEnchanter extends Item {

	public static final String AC_READ = "READ";

	{
		image = ItemSpriteSheet.SCROLL_GYFU;
		defaultAction = AC_READ;
		unique = true;
		bones = false;
	}

	private static final ItemSprite.Glowing GLOW = new ItemSprite.Glowing( 0xCC66FF );

	@Override
	public ItemSprite.Glowing glowing() { return GLOW; }

	@Override
	public boolean isUpgradable() { return false; }

	@Override
	public boolean isIdentified() { return true; }

	@Override
	public int value() { return 0; }

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		actions.add( AC_READ );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );
		if (action.equals( AC_READ )) GameScene.selectItem( selector );
	}

	private static final WndBag.ItemSelector selector = new WndBag.ItemSelector() {
		@Override
		public String textPrompt() { return Messages.get( DevEnchanter.class, "prompt" ); }

		@Override
		public Class<? extends Bag> preferredBag() { return Belongings.Backpack.class; }

		@Override
		public boolean itemSelectable( Item item ) { return ScrollOfEnchantment.enchantable( item ); }

		@Override
		public void onSelect( Item item ) { if (item != null) GameScene.show( new WndDevEnchant( item ) ); }
	};

	//고른 것을 부여함. magic: Weapon.Enchantment나 Armor.Glyph, null이면 지움. 저주를 고르면 저주받고, 아니면 저주가 풀림
	public static void apply( Item item, Object magic ){
		boolean curse = false;
		if (item instanceof Weapon){
			Weapon.Enchantment e = (Weapon.Enchantment) magic;
			curse = e != null && e.curse();
			((Weapon) item).enchant( e );
		} else if (item instanceof Armor){
			Armor.Glyph g = (Armor.Glyph) magic;
			curse = g != null && g.curse();
			((Armor) item).inscribe( g );
		} else return;
		item.cursed = curse;
		item.cursedKnown = true;
		updateQuickslot();
		Hero hero = Dungeon.hero;
		if (hero != null && hero.sprite != null && hero.sprite.parent != null){
			if (magic != null) Enchanting.show( hero, item );
			Sample.INSTANCE.play( Assets.Sounds.READ );
		}
		GLog.p( magic == null ? Messages.get( DevEnchanter.class, "erased", item.name() ) : Messages.get( DevEnchanter.class, "done", item.name() ) );
	}
}
