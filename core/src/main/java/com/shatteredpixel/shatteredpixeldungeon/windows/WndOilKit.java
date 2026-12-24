/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 자객의 기름 추출 세트 창: 무기(지금 발린 것) → 기름 둘 중 하나 → 섞을 것 → 효과 한 줄 → 바르기 / 짜내기
 */
package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.BladeOil;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.OilKit;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.Button;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Group;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Reflection;

public class WndOilKit extends Window {

	private static final int WIDTH = 124, WIDTH_L = 160, GAP = 2, CELL = 18, ON = 0xCC6A6030, OFF = 0x66303030;

	private final OilKit kit;
	private final int width;
	private Group body;

	public WndOilKit( OilKit kit ){
		super();
		this.kit = kit;
		width = (int) Math.min( PixelScene.landscape() ? WIDTH_L : WIDTH, PixelScene.uiCamera.width - chrome.marginHor() );
		//다 쓴 씨앗이 골라져 있으면 맨 기름으로
		if (owned( kit.chosen ) == 0) kit.chosen = BladeOil.Kind.PLAIN;
		build();
	}

	private static int owned( BladeOil.Kind k ){
		if (k.source == null) return 1;
		int n = 0;
		for (Item i : Dungeon.hero.belongings.getAllItems( k.source )) n += i.quantity();
		return n;
	}

	//고를 때마다 안쪽만 다시 그림
	private void build(){
		if (body != null){
			remove( body );
			body.destroy();
		}
		body = new Group();
		add( body );
		final Hero hero = Dungeon.hero;
		final MeleeWeapon w = BladeOil.weapon( hero );
		boolean goo = kit.chosen == BladeOil.Kind.GOO;

		//들고 있는 무기와 발린 것
		ColorBlock bg = new ColorBlock( width, 1, 0x44000000 );
		body.add( bg );
		Image icon = w == null ? new ItemSprite( ItemSpriteSheet.WEAPON_HOLDER ) : new ItemSprite( w );
		body.add( icon );
		RenderedTextBlock name = text( w == null ? Messages.get( this, "no_weapon" ) : Messages.titleCase( w.title() ), 7, w == null ? 0xAAAAAA : 0xFFFFFF, width - 24 );
		name.setPos( 22, 2 );
		float y = name.bottom() + 2;
		if (w != null && w.coats.isEmpty() || w == null){
			RenderedTextBlock t = text( Messages.get( this, "bare" ), 6, 0x999999, width - 24 );
			t.setPos( 22, y );
			y = t.bottom();
		} else for (BladeOil c : w.coats){
			RenderedTextBlock t = text( Messages.get( this, "coat", Messages.titleCase( c.title() ), c.left ), 6, c.kind.color, width - 24 );
			t.setPos( 22, y );
			y = t.bottom() + 1;
		}
		y = Math.max( 20, y + 2 );
		bg.size( width, y );
		icon.x = (20 - icon.width()) / 2f + 1;
		icon.y = (y - icon.height()) / 2f;
		PixelScene.align( icon );
		y += GAP;

		//기름 두 가지
		float half = (width - GAP) / 2f;
		OilTab a = new OilTab( false, goo ), p = new OilTab( true, goo );
		body.add( a );
		body.add( p );
		a.setRect( 0, y, half, 22 );
		p.setRect( half + GAP, y, half, 22 );
		y += 22 + GAP;

		//섞을 것 (맨 기름은 늘, 나머지는 가진 것만)
		int cols = (width + 2) / (CELL + 2), n = 0;
		float left = (width - (cols * (CELL + 2) - 2)) / 2f;
		for (BladeOil.Kind k : BladeOil.Kind.values()){
			int q = owned( k );
			if (q == 0) continue;
			MixCell c = new MixCell( k, q );
			body.add( c );
			c.setRect( left + n % cols * (CELL + 2), y + n / cols * (CELL + 2), CELL, CELL );
			n++;
		}
		y += ((n - 1) / cols + 1) * (CELL + 2) + GAP - 1;

		//효과
		RenderedTextBlock t = text( Messages.titleCase( kit.chosen.title() ) + "  " + Messages.get( this, "hits", BladeOil.hits( hero, kit.chosen, kit.usePlant ) ), 7, kit.chosen.color, width );
		t.setPos( 0, y );
		PixelScene.align( t );
		y = t.bottom() + 2;
		t = text( BladeOil.effect( hero, kit.chosen, kit.usePlant ) + " " + Messages.get( this, "surprise" ), 6, 0, width );
		t.setPos( 0, y );
		PixelScene.align( t );
		y = t.bottom() + 2;
		String no = kit.cannot( hero );
		BladeOil out = no == null ? BladeOil.replaced( hero, w, kit.chosen ) : null;
		if (no != null || out != null){
			t = text( no != null ? no : Messages.get( this, "replace", out.title(), out.left ), 6, no != null ? 0xFF7060 : 0xFFC050, width );
			t.setPos( 0, y );
			PixelScene.align( t );
			y = t.bottom() + 2;
		}

		RedButton coat = new RedButton( Messages.get( this, "do_coat" ), 8 ){
			@Override
			protected void onClick() {
				if (!hero.ready) return;
				hide();
				kit.coat( hero );
			}
		};
		coat.textColor( TITLE_COLOR );
		coat.enable( no == null );
		body.add( coat );
		coat.setRect( 0, y + 1, half, 17 );
		RedButton press = new RedButton( Messages.get( this, "do_press" ), 8 ){
			@Override
			protected void onClick() {
				if (!hero.ready) return;
				hide();
				kit.choosePress();
			}
		};
		body.add( press );
		press.setRect( half + GAP, y + 1, half, 17 );
		resize( width, (int) Math.ceil( press.bottom() ) );
	}

	private RenderedTextBlock text( String s, int size, int color, int maxWidth ){
		RenderedTextBlock t = PixelScene.renderTextBlock( s, size );
		t.maxWidth( maxWidth );
		if (color != 0) t.hardlight( color );
		body.add( t );
		return t;
	}

	//기름 하나: 그림·이름·남은 양과 특징. 누르면 고름
	private class OilTab extends Button {

		private final boolean plant;
		private final ColorBlock bg;
		private final Image icon;
		private final RenderedTextBlock name, note;

		OilTab( boolean plant, boolean dim ){
			super();
			this.plant = plant;
			boolean on = !dim && kit.usePlant == plant;
			bg = new ColorBlock( 1, 1, on ? ON : OFF );
			addToBack( bg );
			icon = new ItemSprite( plant ? ItemSpriteSheet.PLANT_OIL : ItemSpriteSheet.ANIMAL_OIL );
			if (kit.amount( plant ) == 0 || dim) icon.alpha( 0.4f );
			add( icon );
			name = PixelScene.renderTextBlock( Messages.get( WndOilKit.class, plant ? "plant" : "animal" ) + " " + kit.amount( plant ), 6 );
			name.hardlight( kit.amount( plant ) == 0 ? 0xFF7060 : on ? TITLE_COLOR : 0xCCCCCC );
			add( name );
			note = PixelScene.renderTextBlock( Messages.get( WndOilKit.class, plant ? "plant_note" : "animal_note", BladeOil.hits( Dungeon.hero, BladeOil.Kind.PLAIN, plant ) ), 5 );
			note.hardlight( 0xAAAAAA );
			add( note );
		}

		@Override
		protected void layout() {
			super.layout();
			bg.x = x; bg.y = y;
			bg.size( width, height );
			icon.x = x + 1;
			icon.y = y + (height - icon.height()) / 2f;
			PixelScene.align( icon );
			name.maxWidth( (int) width - 18 );
			note.maxWidth( (int) width - 18 );
			name.setPos( x + 17, y + (height - name.height() - note.height() - 2) / 2f );
			PixelScene.align( name );
			note.setPos( x + 17, name.bottom() + 2 );
			PixelScene.align( note );
		}

		@Override
		protected void onClick() {
			Sample.INSTANCE.play( Assets.Sounds.CLICK );
			kit.usePlant = plant;
			if (kit.chosen == BladeOil.Kind.GOO) kit.chosen = BladeOil.Kind.PLAIN;
			build();
		}
	}

	private class MixCell extends Button {

		private final BladeOil.Kind kind;
		private final ColorBlock bg;
		private final Image icon;
		private final BitmapText count;

		MixCell( BladeOil.Kind kind, int quantity ){
			super();
			this.kind = kind;
			bg = new ColorBlock( 1, 1, kit.chosen == kind ? ON : OFF );
			addToBack( bg );
			icon = kind.source == null ? new ItemSprite( kit.usePlant ? ItemSpriteSheet.PLANT_OIL : ItemSpriteSheet.ANIMAL_OIL ) : new ItemSprite( (Item) Reflection.newInstance( kind.source ) );
			add( icon );
			count = new BitmapText( kind.source == null ? "" : Integer.toString( quantity ), PixelScene.pixelFont );
			count.measure();
			add( count );
		}

		@Override
		protected void layout() {
			super.layout();
			bg.x = x; bg.y = y;
			bg.size( width, height );
			icon.x = x + (width - icon.width()) / 2f;
			icon.y = y + (height - icon.height()) / 2f;
			PixelScene.align( icon );
			count.x = x + width - count.width() - 1;
			count.y = y + height - count.baseLine() - 1;
			PixelScene.align( count );
		}

		@Override
		protected void onClick() {
			Sample.INSTANCE.play( Assets.Sounds.CLICK );
			kit.chosen = kind;
			build();
		}

		@Override
		protected String hoverText() {
			return kind.title();
		}
	}
}
