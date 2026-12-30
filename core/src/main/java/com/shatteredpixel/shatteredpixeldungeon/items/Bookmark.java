/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 책갈피 (12-30, 사용자 요청): 무기나 방어구 하나에 부착하는 부착물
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
import com.shatteredpixel.shatteredpixeldungeon.items.armor.glyphs.SpiritGlyph;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.RoseGear;
import com.shatteredpixel.shatteredpixeldungeon.items.bags.Bag;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.LibrarianTrace;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.exotic.ScrollOfEnchantment;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.SpiritEnchant;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MagesStaff;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.MissileWeapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.HeroSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndBag;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndDevEnchant;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundlable;
import com.watabou.utils.Bundle;

import java.util.ArrayList;

/*
 * 붙인 장비는 강화 수치가 1 높은 것으로 치고(level()에 더함 — trueLevel()은 그대로), 저주와 전용 마법을 뺀 마법부여·상형문자 가운데 하나를 골라 씀.
 * 마음대로 고르는 것은 처음 한 번뿐이고, 한 번 고른 책갈피(written)로는 전용 마법 '기록'(Recording)만 깃들게 할 수 있음 (12-31, 사용자 요청).
 * 원래 있던 마법은 Mark.was에 넣어 두었다가 책갈피를 떼면 돌아옴. 고른 마법은 강화해도 사라지지 않음.
 * 장비가 다른 것으로 바뀌는 곳(합성·변환·왕관)에서는 mark를 옮기고, 없어지는 곳(판매·재련·흡수·돌파)에서는 rescue로 돌려줌
 */
public class Bookmark extends Item {

	public static final String AC_ATTACH = "ATTACH", AC_REMOVE = "UNBOOKMARK";

	public static final int BONUS = 1;

	{
		image = ItemSpriteSheet.BOOKMARK;
		stackable = true;
		unique = true;
		bones = false;
		defaultAction = AC_ATTACH;
	}

	//이미 한 번 마법을 고른 책갈피인지
	public boolean written = false;

	//장비에 붙어 있는 책갈피
	public static class Mark implements Bundlable {

		//고른 마법(없으면 마법은 그대로 둔 것)과, 그 대신 넣어 둔 원래 마법
		public Class<?> chosen = null;
		public Bundlable was = null;
		public boolean written = false;

		@Override
		public void storeInBundle( Bundle b ){
			if (chosen != null) b.put( "chosen", chosen );
			if (was != null) b.put( "was", was );
			b.put( "written", written );
		}

		@Override
		public void restoreFromBundle( Bundle b ){
			chosen = b.contains( "chosen" ) ? b.getClass( "chosen" ) : null;
			was = b.contains( "was" ) ? b.get( "was" ) : null;
			written = chosen != null || b.getBoolean( "written" );
		}
	}

	@Override
	public ArrayList<String> actions( Hero hero ){
		ArrayList<String> actions = super.actions( hero );
		actions.add( AC_ATTACH );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ){
		super.execute( hero, action );
		if (action.equals( AC_ATTACH )){
			curUser = hero;
			curItem = this;
			GameScene.selectItem( selector );
		}
	}

	@Override public boolean isUpgradable(){ return false; }
	@Override public boolean isIdentified(){ return true; }
	@Override public int value(){ return 100 * quantity; }

	//새 책갈피와 이미 쓴 책갈피는 한 칸에 겹치지 않음
	@Override public boolean isSimilar( Item item ){ return super.isSimilar( item ) && ((Bookmark) item).written == written; }

	@Override public String desc(){ return super.desc() + "\n\n" + Messages.get( this, written ? "desc_written" : "desc_new" ); }

	@Override
	public void storeInBundle( Bundle b ){
		super.storeInBundle( b );
		b.put( "written", written );
	}

	@Override
	public void restoreFromBundle( Bundle b ){
		super.restoreFromBundle( b );
		written = b.getBoolean( "written" );
	}

	// ───── 장비 쪽에서 묻는 것 ─────

	public static Mark of( Item gear ){
		return gear instanceof Weapon ? ((Weapon) gear).mark : gear instanceof Armor ? ((Armor) gear).mark : null;
	}

	public static int bonus( Item gear ){ return of( gear ) == null ? 0 : BONUS; }

	private static Bundlable magic( Item gear ){
		return gear instanceof Weapon ? ((Weapon) gear).enchantment : ((Armor) gear).glyph;
	}

	//지금 깃든 마법이 책갈피로 고른 것인지 (나중에 다른 마법을 부여했으면 거짓)
	public static boolean holds( Item gear ){
		Mark m = of( gear );
		return m != null && m.chosen != null && magic( gear ) != null && magic( gear ).getClass() == m.chosen;
	}

	//값을 매길 때 볼, 장비 스스로의 마법
	public static Bundlable own( Item gear ){ return holds( gear ) ? of( gear ).was : magic( gear ); }

	public static String note( Item gear ){
		Mark m = of( gear );
		if (m == null) return "";
		String s = Messages.get( Bookmark.class, "note", BONUS );
		if (holds( gear )){
			s += " " + Messages.get( Bookmark.class, "note_magic", title( magic( gear ) ) );
			if (m.was != null) s += " " + Messages.get( Bookmark.class, "note_was", title( m.was ) );
		}
		return s;
	}

	private static String title( Bundlable m ){
		return m instanceof Weapon.Enchantment ? ((Weapon.Enchantment) m).name() : ((Armor.Glyph) m).name();
	}

	// ───── 붙이고 떼기 ─────

	public static boolean fits( Item item ){
		if (item instanceof MissileWeapon || item instanceof RoseGear) return false;
		return ScrollOfEnchantment.enchantable( item ) && of( item ) == null;
	}

	private static final WndBag.ItemSelector selector = new WndBag.ItemSelector() {
		@Override
		public String textPrompt(){ return Messages.get( Bookmark.class, "prompt" ); }

		@Override
		public Class<? extends Bag> preferredBag(){ return Belongings.Backpack.class; }

		@Override
		public boolean itemSelectable( Item item ){ return fits( item ); }

		@Override
		public void onSelect( final Item item ){
			if (item == null) return;
			if (item.cursed || !item.cursedKnown || (magic( item ) instanceof Weapon.Enchantment && ((Weapon.Enchantment) magic( item )).curse())
					|| (magic( item ) instanceof Armor.Glyph && ((Armor.Glyph) magic( item )).curse())){
				GLog.w( Messages.get( Bookmark.class, "cursed" ) );
				return;
			}
			final Bookmark mark = curItem instanceof Bookmark ? (Bookmark) curItem : null;
			if (mark == null) return;
			GameScene.show( new WndDevEnchant( item, WndDevEnchant.BOOKMARK, mark.written ){
				@Override
				protected void picked( Object magic ){ use( curUser, mark, item, magic ); }
			} );
		}
	};

	//magic: 고른 마법부여·상형문자. null이면 장비의 마법은 그대로 둠
	public static void use( Hero hero, Bookmark one, Item gear, Object magic ){
		if (one == null || !hero.belongings.contains( one ) || !hero.ready || !fits( gear )) return;
		one.detach( hero.belongings.backpack );
		attach( gear, magic, one.written );
		hero.sprite.operate( hero.pos );
		if (magic != null) Enchanting.show( hero, gear );
		Sample.INSTANCE.play( Assets.Sounds.READ );
		GLog.p( Messages.get( Bookmark.class, "attached", gear.trueName() ) );
		hero.spendAndNext( 1f );
	}

	public static void attach( Item gear, Object magic ){ attach( gear, magic, false ); }

	//written: 그 책갈피가 이미 마법을 고른 적이 있는지. 마법을 그대로 두고 붙인 것은 고른 것으로 치지 않음
	public static void attach( Item gear, Object magic, boolean written ){
		Mark m = new Mark();
		m.written = written || magic != null;
		if (magic != null){
			//깃든 정령은 완드로 돌아가므로 남겨 둘 것이 없음
			Bundlable was = magic( gear );
			m.was = was instanceof SpiritEnchant || was instanceof SpiritGlyph ? null : was;
			m.chosen = magic.getClass();
		}
		if (gear instanceof Weapon) ((Weapon) gear).mark = m;
		else ((Armor) gear).mark = m;
		if (magic != null) set( gear, magic );
		refresh( gear );
	}

	private static void set( Item gear, Object magic ){
		if (gear instanceof Weapon) ((Weapon) gear).enchant( (Weapon.Enchantment) magic );
		else ((Armor) gear).inscribe( (Armor.Glyph) magic );
	}

	//떼어 냄: 책갈피로 고른 마법은 사라지고 원래 마법이 돌아옴
	public static void remove( Item gear ){
		Mark m = of( gear );
		if (m == null) return;
		boolean mine = holds( gear );
		if (gear instanceof Weapon) ((Weapon) gear).mark = null;
		else ((Armor) gear).mark = null;
		if (mine) set( gear, m.was );
		refresh( gear );
	}

	private static void refresh( Item gear ){
		if (gear instanceof MagesStaff) ((MagesStaff) gear).updateWand( false );
		if (gear instanceof Armor && Dungeon.hero != null && gear.isEquipped( Dungeon.hero ) && Dungeon.hero.sprite instanceof HeroSprite) ((HeroSprite) Dungeon.hero.sprite).updateArmor();
		updateQuickslot();
	}

	public static void removeBy( Hero hero, Item gear ){
		if (of( gear ) == null || !hero.ready) return;
		boolean written = of( gear ).written;
		remove( gear );
		give( hero, written );
		hero.sprite.operate( hero.pos );
		Sample.INSTANCE.play( Assets.Sounds.READ, 1f, 0.8f );
		GLog.i( Messages.get( Bookmark.class, "removed", gear.trueName() ) );
		hero.spendAndNext( 1f );
	}

	//장비가 없어질 때: 책갈피는 영웅에게 돌아옴
	public static void rescue( Item gear ){
		if (gear instanceof com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact) ((com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact) gear).rescueGold();   //도금한 유물의 액체 황금도 돌아옴
		if (of( gear ) == null || Dungeon.hero == null) return;
		boolean written = of( gear ).written;
		remove( gear );
		give( Dungeon.hero, written );
		GLog.i( Messages.get( Bookmark.class, "returned" ) );
	}

	private static void give( Hero hero, boolean written ){
		Bookmark b = new Bookmark();
		b.written = written;
		if (!b.collect( hero.belongings.backpack )) Dungeon.level.drop( b, hero.pos ).sprite.drop();
	}

	// ───── 연금술: 도서관장의 흔적 + 에너지 20 ─────

	public static class Recipe extends com.shatteredpixel.shatteredpixeldungeon.items.Recipe.SimpleRecipe {
		{
			inputs = new Class[]{ LibrarianTrace.class };
			inQuantity = new int[]{ 1 };

			cost = 20;

			output = Bookmark.class;
			outQuantity = 1;
		}
	}
}
